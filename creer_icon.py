#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère l'icône MathCalc : monogramme scientifique lisible à petite taille."""
from PIL import Image, ImageDraw, ImageFont

images = []
for size in (16, 24, 32, 48, 64, 128, 256):
    image = Image.new("RGBA", (size, size), "#10213b")
    draw = ImageDraw.Draw(image)
    pad = max(1, size // 16)
    draw.rounded_rectangle((pad, pad, size-pad-1, size-pad-1),
                           radius=max(2, size // 5), fill="#10213b",
                           outline="#36c5f0", width=max(1, size // 32))
    # Une lettre simple reste identifiable même sur la barre des tâches.
    font_size = max(10, int(size * .56))
    try:
        font = ImageFont.truetype("segoeuib.ttf", font_size)
    except OSError:
        font = ImageFont.load_default()
    label = "M"
    box = draw.textbbox((0, 0), label, font=font)
    draw.text(((size - (box[2]-box[0]))/2, (size - (box[3]-box[1]))/2-box[1]),
              label, font=font, fill="#ffffff", stroke_width=max(0, size//128))
    # Accent orbital discret, sans détails enfantins.
    r = max(1, size // 18)
    draw.ellipse((size-r*3, size-r*3, size-r, size-r), fill="#36c5f0")
    images.append(image)

images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Icône professionnelle MathCalc générée.")
