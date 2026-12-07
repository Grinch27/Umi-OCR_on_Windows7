# Verify real Win7 search/copy, nonzero CropBox, 90-degree rotation, and source bytes.
# A PDF viewer can position highlights differently. Retain page streams and annotations.
# Font coverage is bounded by the recognition dictionaries and the bundled CJK font.

from functools import lru_cache
from math import hypot
from pathlib import Path
from unicodedata import normalize

import fitz


@lru_cache(maxsize=1)
def _font():
    path = Path(__file__).resolve().parents[3] / "fonts" / "UmiOCRSearch-Regular.otf"
    return fitz.Font(fontbuffer=path.read_bytes())


def insert_invisible_lines(page, blocks):
    blocks = [block for block in blocks if block.get("from") != "text" and block.get("text", "").strip()]
    if not blocks:
        return
    font = _font()
    resource_name = "UmiOCRHiddenText"
    used_names = {entry[4] for entry in page.get_fonts()}
    while resource_name in used_names:
        resource_name += "_"
    page.insert_font(fontname=resource_name, fontbuffer=font.buffer)
    derotate = page.derotation_matrix
    # MuPDF's embedded CFF font uses the PDF font bounding box for text search.
    ascent = font.bbox.y1
    font_height = ascent - font.bbox.y0
    for block in blocks:
        # Preserve canonical character equivalence for PDF search and copy.
        text = normalize("NFC", block["text"])
        a, b, c, d = (fitz.Point(point) * derotate for point in block["box"])
        width = hypot(b.x - a.x, b.y - a.y)
        height = hypot(d.x - a.x, d.y - a.y)
        if height > 1.6 * width and len(text) > 1:
            a, b, d = b, c, a
            width, height = height, width
        if width <= 0 or height <= 0:
            raise ValueError("OCR 文字框没有有效面积")
        fontsize = height / font_height
        text_width = font.text_length(text, fontsize=fontsize)
        if text_width <= 0:
            raise ValueError("OCR 文字无法映射到 PDF 字体")
        scale = width / text_width
        cos = (b.x - a.x) / width
        sin = (b.y - a.y) / width
        baseline = a + (d - a) * (ascent / font_height)
        matrix = fitz.Matrix(cos * scale, -sin * scale, sin, cos, 0, 0)
        page.insert_text(
            baseline, text, fontsize=fontsize, fontname=resource_name,
            render_mode=3, morph=(baseline, matrix),
        )


def save_layered_copy(doc, path):
    path = Path(path)
    # Exclusive creation protects the source if the output name conflicts.
    # Close the placeholder before PyMuPDF saves by path: on Windows MuPDF
    # must be able to replace the target file without an open handle.
    with path.open("xb"):
        pass
    try:
        doc.save(str(path), encryption=fitz.PDF_ENCRYPT_KEEP)
    except Exception:
        # Do not let cleanup failure mask the original save exception.
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
