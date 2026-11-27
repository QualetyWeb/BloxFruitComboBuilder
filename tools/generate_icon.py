"""Generate the Windows app icon from code (no binary art assets needed).

Run with a Python that has Pillow installed:

    python tools/generate_icon.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SCALE = 4
CANVAS = 256 * SCALE

FONT_CANDIDATES = (
    Path("C:/Windows/Fonts/segoeuib.ttf"),
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
)


def _font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size)


def build_icon() -> Image.Image:
    image = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    margin = 8 * SCALE
    draw.rounded_rectangle(
        (margin, margin, CANVAS - margin, CANVAS - margin),
        radius=54 * SCALE,
        fill=(18, 20, 25, 255),
        outline=(72, 77, 88, 255),
        width=5 * SCALE,
    )
    # Inset face adds depth without relying on alpha blending.
    inset = 16 * SCALE
    draw.rounded_rectangle(
        (margin + inset, margin + inset, CANVAS - margin - inset, CANVAS - margin - inset),
        radius=42 * SCALE,
        fill=(23, 25, 31, 255),
    )

    font = _font(168 * SCALE)
    text = "B"
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    text_width = right - left
    text_height = bottom - top
    x = (CANVAS - text_width) / 2 - left
    y = (CANVAS - text_height) / 2 - top - 10 * SCALE
    draw.text((x, y), text, font=font, fill=(240, 242, 246, 255))

    # Combo accent bar under the letter.
    bar_width = 92 * SCALE
    bar_height = 12 * SCALE
    bar_x = (CANVAS - bar_width) / 2
    bar_y = 196 * SCALE
    draw.rounded_rectangle(
        (bar_x, bar_y, bar_x + bar_width, bar_y + bar_height),
        radius=bar_height / 2,
        fill=(213, 109, 114, 255),
    )

    return image.resize((256, 256), Image.LANCZOS)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    icon = build_icon()
    png_path = ASSETS / "app.png"
    ico_path = ASSETS / "app.ico"
    icon.save(png_path, "PNG")
    icon.save(
        ico_path,
        "ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"Wrote {png_path}")
    print(f"Wrote {ico_path}")


if __name__ == "__main__":
    main()
