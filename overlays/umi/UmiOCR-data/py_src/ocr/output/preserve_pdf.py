# Keep OCR text searchable without embedding the full 16.4 MB CJK font.
# Target runtime: CPython 3.8.10 / PyMuPDF 1.24.11.
# Win7 viewer acceptance remains pending; verify Unicode, image streams, and page pixels.
# The bundled OTF is metrics-only; PDF text uses a non-embedded CIDFont + ToUnicode.
# CID capacity is finite; the official PP-OCRv6 dictionary reference has 18,708 characters.


from functools import lru_cache
from math import hypot
from pathlib import Path
import re

import fitz


_CJK_FONT_GROUPS = (
    ("china-s", "china-ss"),
    ("china-t", "china-ts"),
    ("japan", "japan-s"),
    ("korea", "korea-s"),
)
_CID_RANGES = (
    (0x4E00, 0x9FFF),  # CJK Unified Ideographs: safe one-codepoint placeholders.
    (0x3400, 0x4DBF),  # CJK Extension A.
    (0xF900, 0xFAFF),  # CJK Compatibility Ideographs.
    (0xE000, 0xF8FF),  # BMP Private Use Area.
)


@lru_cache(maxsize=1)
def _font():
    # The bundled font is used for metrics only; it is never embedded in the PDF.
    path = Path(__file__).resolve().parents[3] / "fonts" / "UmiOCRSearch-Regular.otf"
    if path.is_file():
        return fitz.Font(fontbuffer=path.read_bytes())
    return _fallback_font()


@lru_cache(maxsize=1)
def _fallback_font():
    return fitz.Font("cjk")


@lru_cache(maxsize=65536)
def _glyph_width(char):
    font = _font()
    try:
        if font.has_glyph(ord(char)):
            return font.text_length(char, fontsize=1000)
    except Exception:
        pass
    return _fallback_font().text_length(char, fontsize=1000)


def _text_width(text, fontsize):
    width = sum(_glyph_width(char) for char in text if char != "\n")
    return width * fontsize / 1000


def choose_layer_fontname(doc):
    """Choose a built-in CJK font family unused by the source PDF."""
    used_names = {
        entry[4]
        for page in doc
        for entry in page.get_fonts(full=True)
        if len(entry) > 4
    }
    for family in _CJK_FONT_GROUPS:
        if not any(name in used_names for name in family):
            return family[0]
    raise RuntimeError(
        "源 PDF 已使用全部内置 CJK 字体族，无法安全添加独立 OCR 字体资源。"
    )


def _cid_for_index(index):
    for first, last in _CID_RANGES:
        capacity = last - first + 1
        if index < capacity:
            return first + index
        index -= capacity
    raise ValueError("PDF OCR 文字层的唯一字符数量超过 16-bit CID 容量。")


def _make_placeholder(text, char_to_cid, cid_to_char):
    result = []
    for char in text:
        if char == "\n":
            result.append("\n")
            continue
        cid = char_to_cid.get(char)
        if cid is None:
            cid = _cid_for_index(len(char_to_cid))
            char_to_cid[char] = cid
            cid_to_char[cid] = char
        result.append(chr(cid))
    return "".join(result)


def insert_invisible_lines(page, blocks, char_to_cid, cid_to_char, fontname):
    blocks = [
        block
        for block in blocks
        if block.get("from") != "text" and block.get("text", "").strip()
    ]
    if not blocks:
        return

    font = _font()
    derotate = page.derotation_matrix
    ascent = font.bbox.y1
    font_height = font.bbox.y1 - font.bbox.y0

    for block in blocks:
        text = block["text"]
        placeholder = _make_placeholder(text, char_to_cid, cid_to_char)
        a, b, c, d = (
            fitz.Point(point) * derotate for point in block["box"]
        )
        width = hypot(b.x - a.x, b.y - a.y)
        height = hypot(d.x - a.x, d.y - a.y)
        if height > 1.6 * width and len(text) > 1:
            a, b, d = b, c, a
            width, height = height, width
        if width <= 0 or height <= 0:
            raise ValueError("OCR 文字框没有有效面积")

        fontsize = height / font_height
        text_width = _text_width(text, fontsize)
        if text_width <= 0:
            raise ValueError("OCR 文字无法计算有效宽度")

        scale = width / text_width
        cos = (b.x - a.x) / width
        sin = (b.y - a.y) / width
        baseline = a + (d - a) * (ascent / font_height)
        matrix = fitz.Matrix(cos * scale, -sin * scale, sin, cos, 0, 0)
        page.insert_text(
            baseline,
            placeholder,
            fontsize=fontsize,
            fontname=fontname,
            render_mode=3,
            morph=(baseline, matrix),
        )


def _build_tounicode_cmap(cid_to_char):
    cids = sorted(cid_to_char)
    lines = [
        "/CIDInit /ProcSet findresource begin",
        "12 dict begin",
        "begincmap",
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
        "/CMapName /UmiOCR-ToUnicode def",
        "/CMapType 2 def",
        "1 begincodespacerange",
        "<%04X> <%04X>" % (cids[0], cids[-1]),
        "endcodespacerange",
    ]
    for offset in range(0, len(cids), 100):
        group = cids[offset:offset + 100]
        lines.append("%d beginbfchar" % len(group))
        for cid in group:
            destination = cid_to_char[cid].encode("utf-16-be").hex().upper()
            lines.append("<%04X> <%s>" % (cid, destination))
        lines.append("endbfchar")
    lines.extend([
        "endcmap",
        "CMapName currentdict /CMap defineresource pop",
        "end",
        "end",
    ])
    return "\n".join(lines).encode("ascii")


def _format_pdf_number(value):
    if abs(value) < 0.0005:
        return "0"
    return ("%.3f" % value).rstrip("0").rstrip(".")


def _build_width_array(cid_to_char):
    groups = []
    current_start = None
    current_widths = []
    previous_cid = None

    for cid in sorted(cid_to_char):
        if previous_cid is None or cid != previous_cid + 1:
            if current_start is not None:
                groups.append((current_start, current_widths))
            current_start = cid
            current_widths = []
        width = _glyph_width(cid_to_char[cid])
        current_widths.append(_format_pdf_number(width))
        previous_cid = cid

    if current_start is not None:
        groups.append((current_start, current_widths))

    parts = []
    for start, widths in groups:
        parts.append(str(start))
        parts.append("[ " + " ".join(widths) + " ]")
    return "[ " + " ".join(parts) + " ]"


def _install_unicode_cid_font(doc, fontname, cid_to_char):
    if not cid_to_char:
        return

    font_xrefs = {
        entry[0]
        for page in doc
        for entry in page.get_fonts(full=True)
        if len(entry) > 4 and entry[4] == fontname
    }
    if not font_xrefs:
        raise RuntimeError("未找到 OCR 文字层的内置 CIDFont 资源。")

    cmap_xref = doc.get_new_xref()
    doc.update_object(cmap_xref, "<<>>")
    doc.update_stream(
        cmap_xref,
        _build_tounicode_cmap(cid_to_char),
        compress=True,
    )
    width_array = _build_width_array(cid_to_char)

    for font_xref in font_xrefs:
        kind, value = doc.xref_get_key(font_xref, "DescendantFonts")
        match = re.search(r"(\d+)\s+0\s+R", value)
        if kind != "array" or not match:
            raise RuntimeError("无法解析 OCR CIDFont 的 DescendantFonts。")
        descendant_xref = int(match.group(1))

        # The text stream contains 16-bit CIDs, not Unicode code units.
        # ToUnicode maps each CID back to the exact original Unicode string.
        doc.xref_set_key(font_xref, "Encoding", "/Identity-H")
        doc.xref_set_key(font_xref, "ToUnicode", "%d 0 R" % cmap_xref)
        doc.xref_set_key(
            descendant_xref,
            "CIDSystemInfo",
            "<< /Registry (Adobe) /Ordering (Identity) /Supplement 0 >>",
        )
        doc.xref_set_key(descendant_xref, "DW", "1000")
        doc.xref_set_key(descendant_xref, "W", width_array)


def save_layered_copy(doc, path, fontname, cid_to_char):
    path = Path(path)
    # Exclusive creation protects the source if the output name conflicts.
    # Close the placeholder before PyMuPDF saves by path on Windows.
    with path.open("xb"):
        pass
    try:
        _install_unicode_cid_font(doc, fontname, cid_to_char)
        doc.save(
            str(path),
            garbage=4,
            deflate=True,
            deflate_fonts=True,
            deflate_images=False,
            encryption=fitz.PDF_ENCRYPT_KEEP,
        )
    except Exception:
        # Do not let cleanup failure mask the original save exception.
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
