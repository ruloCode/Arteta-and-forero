"""
Generate favicon, apple-touch-icon, OG image and web manifest assets
from the Arteta & Forero brand kit.

Inputs (existing in repo):
    assets/logos/arteta-forero-simbolo.png
    assets/logos/arteta-forero-logo-principal-claro.png

Outputs (overwritten in assets/meta/):
    favicon.ico              (16, 32, 48 multi-size)
    favicon-16.png
    favicon-32.png
    favicon-180.png          (apple-touch source size)
    favicon-192.png          (PWA / android)
    favicon-512.png          (PWA / android)
    apple-touch-icon.png     (180x180, bone bg)
    og-image.png             (1200x630)
    og-image.jpg             (1200x630)
    site.webmanifest

Re-run after updating brand assets:
    python3 scripts/build-meta-assets.py
"""

from __future__ import annotations

import json
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGOS = os.path.join(ROOT, "assets", "logos")
OUT = os.path.join(ROOT, "assets", "meta")
os.makedirs(OUT, exist_ok=True)

GREEN = (27, 53, 33)
GREEN_DEEP = (18, 38, 24)
BONE = (255, 253, 244)
BEIGE = (221, 217, 197)


def trim_alpha(img: Image.Image) -> Image.Image:
    bbox = img.split()[-1].getbbox()
    return img.crop(bbox) if bbox else img


def fit_inside(src: Image.Image, target: int) -> Image.Image:
    sw, sh = src.size
    if sw >= sh:
        new_w = target
        new_h = max(1, int(round(target * sh / sw)))
    else:
        new_h = target
        new_w = max(1, int(round(target * sw / sh)))
    return src.resize((new_w, new_h), Image.LANCZOS)


def load_font(paths: list[tuple[str, int]], size: int) -> ImageFont.ImageFont:
    """Try a list of (path, ttc_index) pairs; fall back to default."""
    for path, index in paths:
        try:
            return ImageFont.truetype(path, size, index=index)
        except Exception:
            continue
    return ImageFont.load_default()


simbolo = trim_alpha(
    Image.open(os.path.join(LOGOS, "arteta-forero-simbolo.png")).convert("RGBA")
)
principal_claro = trim_alpha(
    Image.open(os.path.join(LOGOS, "arteta-forero-logo-principal-claro.png")).convert(
        "RGBA"
    )
)


def make_favicon_transparent(size: int, padding_ratio: float = 0.12) -> Image.Image:
    """Símbolo A&F centered on transparent canvas."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    target = max(1, int(size * (1 - 2 * padding_ratio)))
    resized = fit_inside(simbolo, target)
    pos = ((size - resized.size[0]) // 2, (size - resized.size[1]) // 2)
    canvas.paste(resized, pos, resized)
    return canvas


for size in (16, 32, 180, 192, 512):
    fav = make_favicon_transparent(size)
    fav.save(os.path.join(OUT, f"favicon-{size}.png"), "PNG", optimize=True)


ico_sizes = [(16, 16), (32, 32), (48, 48)]
ico_base = make_favicon_transparent(48)
ico_base.save(
    os.path.join(OUT, "favicon.ico"),
    format="ICO",
    sizes=ico_sizes,
)


def make_apple_touch(size: int = 180) -> Image.Image:
    """Símbolo on bone background — no transparency (iOS adds rounded corners)."""
    canvas = Image.new("RGB", (size, size), BONE)
    target = int(size * 0.66)
    resized = fit_inside(simbolo, target)
    rgba_canvas = canvas.convert("RGBA")
    pos = ((size - resized.size[0]) // 2, (size - resized.size[1]) // 2)
    rgba_canvas.paste(resized, pos, resized)
    return rgba_canvas.convert("RGB")


make_apple_touch(180).save(
    os.path.join(OUT, "apple-touch-icon.png"), "PNG", optimize=True
)


def build_og_image() -> Image.Image:
    W, H = 1200, 630
    og = Image.new("RGB", (W, H), GREEN_DEEP)

    bright = Image.new("RGB", (W, H), GREEN)
    radial = Image.new("L", (W, H), 0)
    rdraw = ImageDraw.Draw(radial)
    rdraw.ellipse((-260, -260, W + 260, H + 260), fill=110)
    radial = radial.filter(ImageFilter.GaussianBlur(220))
    og = Image.composite(bright, og, radial)

    draw = ImageDraw.Draw(og)

    border_inset = 40
    draw.rectangle(
        (border_inset, border_inset, W - border_inset, H - border_inset),
        outline=BEIGE,
        width=1,
    )

    target_logo_w = int(W * 0.5)
    pw, ph = principal_claro.size
    new_w = target_logo_w
    new_h = int(round(target_logo_w * ph / pw))
    logo_resized = principal_claro.resize((new_w, new_h), Image.LANCZOS)
    logo_x = (W - new_w) // 2
    logo_y = int(H * 0.18)
    og_rgba = og.convert("RGBA")
    og_rgba.paste(logo_resized, (logo_x, logo_y), logo_resized)
    og = og_rgba.convert("RGB")
    draw = ImageDraw.Draw(og)

    serif_italic = load_font(
        [
            ("/System/Library/Fonts/Supplemental/Baskerville.ttc", 1),
            ("/System/Library/Fonts/Supplemental/Baskerville.ttc", 0),
            ("/System/Library/Fonts/Supplemental/Georgia Italic.ttf", 0),
        ],
        size=34,
    )
    serif_caps = load_font(
        [
            ("/System/Library/Fonts/Supplemental/Baskerville.ttc", 0),
            ("/System/Library/Fonts/Supplemental/Georgia.ttf", 0),
        ],
        size=18,
    )

    tagline = "Estrategia legal con visión de negocio."
    tagline_y = logo_y + new_h + 36
    bbox = draw.textbbox((0, 0), tagline, font=serif_italic)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, tagline_y), tagline, fill=BONE, font=serif_italic)

    rule_y = tagline_y + 70
    rule_half = 28
    draw.line(
        [(W // 2 - rule_half, rule_y), (W // 2 + rule_half, rule_y)],
        fill=BEIGE,
        width=1,
    )

    bottom = "MMXXVI  ·  BOGOTÁ  ·  COLOMBIA"
    bbox2 = draw.textbbox((0, 0), bottom, font=serif_caps)
    bw = bbox2[2] - bbox2[0]
    draw.text(((W - bw) // 2, rule_y + 20), bottom, fill=BEIGE, font=serif_caps)

    return og


og = build_og_image()
og.save(os.path.join(OUT, "og-image.png"), "PNG", optimize=True)
og.save(os.path.join(OUT, "og-image.jpg"), "JPEG", quality=88, optimize=True)


manifest = {
    "name": "Arteta & Forero — Abogados",
    "short_name": "Arteta & Forero",
    "description": "Estrategia legal con visión de negocio.",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#fffdf4",
    "theme_color": "#1b3521",
    "icons": [
        {
            "src": "./assets/meta/favicon-192.png",
            "sizes": "192x192",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "./assets/meta/favicon-512.png",
            "sizes": "512x512",
            "type": "image/png",
            "purpose": "any",
        },
        {
            "src": "./assets/meta/apple-touch-icon.png",
            "sizes": "180x180",
            "type": "image/png",
            "purpose": "maskable",
        },
    ],
}

with open(os.path.join(OUT, "site.webmanifest"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)


print("Generated meta assets in:", OUT)
for name in sorted(os.listdir(OUT)):
    path = os.path.join(OUT, name)
    print(f"  {name}  ({os.path.getsize(path):,} bytes)")
