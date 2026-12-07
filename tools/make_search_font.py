# Verify glyph and ToUnicode output on the bundled PyMuPDF version and target viewer.
# Keep the original outlines and OFL copyright, and rename the derivative font.
# Remove Unicode aliases only when the canonical code point has the same glyph.

from pathlib import Path
import sys
from unicodedata import normalize

from fontTools.ttLib import TTFont


def prepare(source, destination):
    with TTFont(source, recalcTimestamp=False) as font:
        original_cmap = font.getBestCmap()
        for table in font["cmap"].tables:
            if not table.isUnicode() or not hasattr(table, "cmap"):
                continue
            for code, glyph in list(table.cmap.items()):
                canonical = " " if code == 0xA0 else normalize("NFC", chr(code))
                if len(canonical) == 1 and ord(canonical) != code and original_cmap.get(ord(canonical)) == glyph:
                    table.cmap.pop(code)
        names = {
            1: "Umi OCR Search", 3: "Umi OCR Search Regular 2.004",
            4: "Umi OCR Search Regular", 6: "UmiOCRSearch-Regular", 16: "Umi OCR Search",
        }
        for name in font["name"].names:
            if name.nameID in names:
                name.string = names[name.nameID].encode(name.getEncoding())
        cff = font["CFF "].cff
        cff.fontNames[0] = names[6]
        top = cff.topDictIndex[0]
        top.FullName = names[4]
        top.FamilyName = names[1]
        font.save(destination)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
