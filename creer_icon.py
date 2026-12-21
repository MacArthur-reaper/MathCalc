#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génère l'icône MathCalc : monogramme scientifique lisible à petite taille."""
from PIL import Image, ImageDraw

images = []
for size in (16, 24, 32, 48, 64, 128, 256):
    scale = 4
    s = size * scale
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    pad = max(scale, size // 16 * scale)
    draw.rounded_rectangle((pad, pad, s-pad-1, s-pad-1),
                           radius=max(2*scale, size // 5 * scale), fill="#10213b",
                           outline="#36c5f0", width=max(scale, size // 40 * scale))
    # Monogramme en tracés géométriques, sans police ni glyphes flous.
    left, top, right, bottom = (size * v * scale for v in (.25, .27, .75, .73))
    mid = size * .5 * scale
    draw.polygon([
        (left, bottom), (left, top), (left+size*.09*scale, top),
        (mid, top+size*.20*scale), (right-size*.09*scale, top),
        (right, top), (right, bottom), (right-size*.10*scale, bottom),
        (right-size*.10*scale, top+size*.18*scale),
        (mid, top+size*.38*scale), (left+size*.10*scale, top+size*.18*scale),
        (left+size*.10*scale, bottom),
    ], fill="#ffffff")
    radius = max(1, s // 22)
    draw.ellipse((s-pad-radius*3, s-pad-radius*3, s-pad-radius,
                  s-pad-radius), fill="#36c5f0")
    images.append(image.resize((size, size), Image.Resampling.LANCZOS))

images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Icône professionnelle MathCalc générée.")
