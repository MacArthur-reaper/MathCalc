#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Création d'une icône MathCalc très visible, professionnelle et enfantine.
Style : grand M coloré, calculatrice, boutons vifs, écran souriant.
"""

from PIL import Image, ImageDraw, ImageFont

Tailles = [16, 32, 48, 64, 128, 256]
images = []

for taille in Tailles:
    img = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fond rond coloré (plus visible qu'un carré)
    marge = max(1, taille // 12)
    draw.ellipse([marge, marge, taille - marge, taille - marge], fill="#2563eb")

    # Cercle intérieur plus clair pour profondeur
    marge2 = max(3, taille // 6)
    draw.ellipse([marge2, marge2, taille - marge2, taille - marge2], fill="#3b82f6")

    # Grand "M" blanc au centre (MathCalc)
    try:
        font = ImageFont.truetype("arialbd.ttf", max(12, taille // 2))
    except Exception:
        try:
            font = ImageFont.truetype("arial.ttf", max(12, taille // 2))
        except Exception:
            font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), "M", font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(((taille - tw) // 2, (taille - th) // 2 - 1), "M", fill="#ffffff", font=font)

    # Petit symbole calculatrice en bas à droite (plus petit)
    bs = max(4, taille // 5)
    bx = taille - bs - max(2, taille // 12)
    by = taille - bs - max(2, taille // 12)
    # Boîtier calculatrice
    draw.rounded_rectangle([bx, by, bx + bs, by + bs], radius=max(2, bs // 5), fill="#10b981")
    # Boutons minuscules
    bw2 = max(2, bs // 4)
    for i in range(2):
        for j in range(2):
            b2x = bx + max(1, bs // 8) + i * (bw2 + max(1, bs // 8))
            b2y = by + max(1, bs // 8) + j * (bw2 + max(1, bs // 8))
            draw.rectangle([b2x, b2y, b2x + bw2, b2y + bw2], fill="#ffffff")

    images.append(img)

images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Nouvelle icône MathCalc créée avec succès")
