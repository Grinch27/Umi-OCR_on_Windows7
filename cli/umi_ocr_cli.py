# CLI engineering candidate: real Win7 and mixed-PDF
# acceptance remain pending. Preserve GUI packages and original PDF content.
# Reuse the installed variant's OCR API and the existing non-embedded CID writer.
# Validate Unicode paths, blank/rotated/cropped pages, exit codes and output conflicts.

import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import site
import sys


DATA = Path(__file__).resolve().parent
DLL_HANDLES = []


def load_api(threads):
    packages = DATA / "site-packages"
    site.addsitedir(str(packages))
    sys.path.insert(0, str(DATA))
    sys.path.insert(0, str(DATA / "py_src/imports"))
    # Keep the existing CRT search path; Qt GUI binaries are not required.
    runtime = packages / "PySide2"
    if runtime.is_dir():
        os.environ["PATH"] = str(runtime) + os.pathsep + os.environ.get("PATH", "")
        if hasattr(os, "add_dll_directory"):
            DLL_HANDLES.append(os.add_dll_directory(str(runtime)))
    plugin = DATA / "plugins/PPOCR-ncnn-CPU/ppocr_ocr.py"
    spec = importlib.util.spec_from_file_location("ocr_plugin", str(plugin))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Api({"num_threads": threads})


def get_blocks(result):
    if result["code"] == 100:
        return result["data"]
    if result["code"] == 101:
        return []
    raise RuntimeError(result.get("data", "OCR failed"))


def existing_boxes(page, fitz):
    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    clip = page.rect * page.derotation_matrix
    boxes = []
    for block in page.get_text("dict", clip=clip, flags=flags)["blocks"]:
        if block["type"] != 0:
            continue
        for line in block["lines"]:
            text = "".join(span["text"] for span in line["spans"])
            if not text.strip() or "\ufffd" in text:
                continue
            bounds = fitz.Rect()
            if line["dir"][0] >= 0.99:
                for span in line["spans"]:
                    rect = fitz.Rect(span["bbox"])
                    ascent, descent = span["ascender"], span["descender"]
                    if ascent > descent:
                        rect.y0 = span["origin"][1] - span["size"] * ascent / (ascent - descent)
                        rect.y1 = rect.y0 + span["size"]
                    bounds |= rect
            if bounds.is_empty:
                bounds = fitz.Rect(line["bbox"])
            boxes.append(bounds * page.rotation_matrix)
    return boxes


def covers_existing(box, originals, fitz):
    xs, ys = zip(*box)
    line = fitz.Rect(min(xs), min(ys), max(xs), max(ys))
    for original in originals:
        overlap = line & original
        if (not overlap.is_empty and overlap.width >= 0.65 * line.width
                and overlap.height >= 0.25 * line.height):
            return True
    return False


def process_pdf(api, source, destination, dpi):
    import fitz
    # Load the original writer without the GUI package initialization.
    writer_path = DATA / "py_src/ocr/output/preserve_pdf.py"
    spec = importlib.util.spec_from_file_location("cli_preserve_pdf", str(writer_path))
    writer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(writer)
    choose_layer_fontname = writer.choose_layer_fontname
    insert_invisible_lines = writer.insert_invisible_lines
    save_layered_copy = writer.save_layered_copy

    with fitz.open(str(source)) as doc:
        if not doc.is_pdf or doc.is_encrypted:
            raise ValueError("Only unencrypted PDF inputs are supported in this candidate")
        fontname = None
        char_to_cid, cid_to_char = {}, {}
        for page in doc:
            originals = existing_boxes(page, fitz)
            if not (page.get_image_info() or (not originals and page.get_contents())):
                continue
            zoom = dpi / 72
            if math.ceil(page.rect.width * zoom) * math.ceil(page.rect.height * zoom) > 48000000:
                raise ValueError("Page exceeds 48 million render pixels")
            pixmap = page.get_pixmap(dpi=dpi, alpha=False, annots=False)
            blocks = get_blocks(api.runBytes(pixmap.tobytes("png")))
            x, y = pixmap.x, pixmap.y
            del pixmap
            for block in blocks:
                block["box"] = [[(px + x) / zoom, (py + y) / zoom]
                                for px, py in block["box"]]
            blocks = [block for block in blocks
                      if not covers_existing(block["box"], originals, fitz)]
            if blocks:
                if fontname is None:
                    fontname = choose_layer_fontname(doc)
                insert_invisible_lines(page, blocks, char_to_cid, cid_to_char, fontname)
        save_layered_copy(doc, destination, fontname, cid_to_char)


def main():
    parser = argparse.ArgumentParser(description="Offline PP-OCRv6 CPU CLI candidate")
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--threads", type=int, choices=(1, 2, 4), default=2)
    parser.add_argument("--dpi", type=int, choices=(300, 400), default=300)
    args = parser.parse_args()
    api = None
    try:
        if args.output_dir is not None:
            args.output_dir.mkdir(parents=True, exist_ok=True)
        api = load_api(args.threads)
        error = api.start({})
        if error:
            raise RuntimeError(error)
        for source in args.inputs:
            source = source.resolve(strict=True)
            if source.suffix.lower() == ".pdf":
                directory = args.output_dir or source.parent
                destination = directory / (source.stem + ".layered.pdf")
                process_pdf(api, source, destination, args.dpi)
                result = {"input": str(source), "output": str(destination), "code": 100}
            else:
                blocks = get_blocks(api.runPath(source))
                result = {"input": str(source), "code": 100 if blocks else 101, "data": blocks}
            print(json.dumps(result, ensure_ascii=False), flush=True)
        return 0
    except (OSError, RuntimeError, ValueError, ImportError) as error:
        print(str(error), file=sys.stderr)
        return 1
    finally:
        if api is not None:
            api.stop()


if __name__ == "__main__":
    sys.exit(main())
