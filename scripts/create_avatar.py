"""Crée l'avatar stylisé de Youssef à partir de sa photo (effet dessin animé + HD).

Le service de génération d'image IA étant indisponible (credential invalide),
on utilise un traitement local : lissage bilatéral, masque de contours,
suréchantillonnage Lanczos, vignette dorée et calligraphie.

    python scripts/create_avatar.py
"""

from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(r"C:\Users\youssef\Pictures\Camera Roll\WIN_20261126_01_37_46_Pro.jpg")
OUT = ROOT / "mobile" / "www" / "assets" / "youssef_avatar.png"
FONT_SCRIPT = Path(r"C:\Windows\Fonts\FRSCRIPT.TTF")
FONT_BOLD = Path(r"C:\Windows\Fonts\georgiab.ttf")

SIZE = 1024


def cartoon(image: Image.Image) -> Image.Image:
    arr = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    arr = cv2.bilateralFilter(arr, 9, 60, 60)
    arr = cv2.medianBlur(arr, 5)
    gray = cv2.cvtColor(arr, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                  cv2.THRESH_BINARY, 9, 9)
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    outlined = cv2.bitwise_and(arr, edges)
    result = cv2.addWeighted(arr, 0.35, outlined, 0.65, 0)
    result = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    out = Image.fromarray(result)
    return ImageEnhance.Color(out).enhance(1.25)


def background() -> Image.Image:
    image = Image.new("RGB", (SIZE, SIZE))
    pixels = image.load()
    for y in range(SIZE):
        for x in range(SIZE):
            glow = math.hypot(x - SIZE / 2, y - SIZE / 2) / SIZE
            r = int(232 - 40 * glow)
            g = int(244 - 30 * glow)
            b = int(255 - 8 * glow)
            pixels[x, y] = (r, g, b)
    draw = ImageDraw.Draw(image, "RGBA")
    cx, cy = SIZE // 2, SIZE // 2 + 90
    for i in range(16):
        angle = i * (360 / 16)
        rad = math.radians(angle)
        x1 = cx + math.cos(rad) * 320
        y1 = cy + math.sin(rad) * 320
        x2 = cx + math.cos(rad) * 900
        y2 = cy + math.sin(rad) * 900
        draw.line((x1, y1, x2, y2), fill=(242, 193, 78, 18), width=26)
    return image


def main() -> None:
    photo = Image.open(SOURCE).convert("RGB")
    # Carré centré sur le visage et le pouce levé.
    crop = photo.crop((470, 240, 1150, 720))
    crop = cartoon(crop)
    crop = crop.resize((820, 820), Image.Resampling.LANCZOS)
    crop = crop.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))

    image = background()
    mask = Image.new("L", (820, 820), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 819, 819), fill=255)

    ring = Image.new("RGBA", (860, 860), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse((0, 0, 859, 859), fill=(217, 154, 9, 255))
    rd.ellipse((14, 14, 845, 845), fill=(255, 243, 200, 255))
    image.paste(ring, ((SIZE - 860) // 2, 120), ring)
    image.paste(crop, ((SIZE - 820) // 2, 140), mask)

    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(FONT_SCRIPT), 104)
    label = "Youssef"
    bbox = draw.textbbox((0, 0), label, font=font)
    width = bbox[2] - bbox[0]
    x = (SIZE - width) // 2
    y = 8
    draw.text((x + 3, y + 4), label, font=font, fill=(92, 61, 0))
    draw.text((x, y), label, font=font, fill=(217, 154, 9))

    small_font = ImageFont.truetype(str(FONT_BOLD), 26)
    sub = "THE BLACK BEAST"
    sw = draw.textbbox((0, 0), sub, font=small_font)[2]
    draw.text(((SIZE - sw) // 2, 975), sub, font=small_font, fill=(120, 90, 20))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT, "PNG", optimize=True)
    print(f"OK {OUT.relative_to(ROOT)} ({OUT.stat().st_size} octets)")


if __name__ == "__main__":
    main()
