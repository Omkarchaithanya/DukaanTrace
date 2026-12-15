"""Regenerate the checked-in unfamiliar-invoice fixture used by the demo screenshots.

The fixture is a *documented, fixed* invoice so that every checked-in screenshot
and every browser acceptance run sees exactly the same pixels and therefore the
same reading. Run with::

    .venv\\Scripts\\python.exe evals/make_invoice_fixture.py

The image contains no real merchant data: the supplier, item and amount are
illustrative and the invoice date is deliberately absent so the reader has to
ask the merchant for it.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "src" / "fixtures" / "held_out_invoice_demo.png"

# Fixed content: the same text every time, so the fixture is reproducible.
# There is deliberately no invoice date, so the reader must ask the merchant
# for it instead of guessing one.
LINES = [
    ("KADAMBA PACKAGING WORKS", "title"),
    ("GSTIN 29ABCDE1234F1Z8", "small"),
    ("", "gap"),
    ("Vendor: Kadamba Packaging Works", "body"),
    ("Item description: Corrugated sheets bundle", "body"),
    ("", "gap"),
    ("Amount payable: INR 96,250.00", "total"),
    ("", "gap"),
    ("Terms: payment on delivery", "small"),
]

FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]


def _font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def render() -> Image.Image:
    width, height = 1100, 520
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle([24, 24, width - 24, height - 24], outline=(40, 40, 40), width=3)
    y = 56
    for text, kind in LINES:
        if kind == "gap":
            y += 24
            continue
        size = 44 if kind == "title" else 34 if kind == "body" else 28
        font = _font(size)
        # No ruled box around the amount: a drawn border makes the OCR engine
        # treat the line as a table cell and drop the text entirely.
        draw.text((70, y), text, fill=(10, 10, 10), font=font)
        y += size + 18
    return image


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    render().save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
