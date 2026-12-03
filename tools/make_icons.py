"""Generate PWA icons. Run: python3 tools/make_icons.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "icons"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
INK, PAPER, AMBER = (20, 33, 61), (250, 247, 240), (242, 165, 65)


def icon(size, maskable=False, rounded=True):
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable or not rounded:
        d.rectangle([0, 0, s, s], fill=INK)
    else:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=INK)
    scale = 0.62 if maskable else 0.78
    font = ImageFont.truetype(FONT, int(s * 0.30 * scale / 0.78))
    text = "1600"
    w = d.textlength(text, font=font)
    asc, desc = font.getmetrics()
    y = s * 0.5 - (asc + desc) * 0.62
    d.text(((s - w) / 2, y), text, font=font, fill=PAPER)
    bar_w = w * 0.55
    by = y + (asc + desc) * 1.02
    d.rounded_rectangle([(s - bar_w) / 2, by, (s + bar_w) / 2, by + s * 0.035 * scale / 0.78],
                        radius=int(s * 0.02), fill=AMBER)
    return img.resize((size, size), Image.LANCZOS)


icon(192).save(OUT / "icon-192.png")
icon(512).save(OUT / "icon-512.png")
icon(512, maskable=True).save(OUT / "icon-maskable-512.png")
icon(180, rounded=False).convert("RGB").save(OUT / "apple-touch-icon.png")
icon(32).save(OUT / "favicon-32.png")
print("ok")
