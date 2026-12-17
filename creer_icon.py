#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Création d'une icône MathCalc professionnelle et enfantines.
Style : calculatrice 3D colorée, boutons multicolores, écran lumineux.
"""

from PIL import Image, ImageDraw, ImageFont

Tailles = [16, 32, 48, 64, 128, 256]
images = []

for taille in Tailles:
    img = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fond arrondi (boîtier de la calculatrice)
    marge = max(2, taille // 10)
    boitier = [marge, marge, taille - marge, taille - marge]
    draw.rounded_rectangle(boitier, radius=max(4, taille // 8), fill="#4f46e5")

    # Écran (en haut)
    screen_marge = max(3, taille // 8)
    ecran = [screen_marge, screen_marge, taille - screen_marge, taille // 3]
    draw.rounded_rectangle(ecran, radius=max(3, taille // 20), fill="#e0e7ff")

    # Symbole mathématique sur l'écran
    try:
        font = ImageFont.truetype("arial.ttf", max(10, taille // 3))
    except Exception:
        font = ImageFont.load_default()
    draw.text((taille // 2, taille // 5), "∫", fill="#4f46e5",
              anchor="mm", font=font)

    # Boutons colorés (2x2) en bas
    bw = max(4, (taille - 3 * marge) // 2)
    bh = bw
    by = taille - marge - bh

    boutons = [
        (marge, by, "#ef4444", "+"),
        (marge + bw + marge, by, "#10b981", "-"),
        (marge, by + bh + marge, "#f59e0b", "×"),
        (marge + bw + marge, by + bh + marge, "#06b6d4", "="),
    ]
    for bx, by2, couleur, symbole in boutons:
        draw.rounded_rectangle([bx, by2, bx + bw, by2 + bh],
                               radius=max(3, taille // 16), fill=couleur)
        try:
            f2 = ImageFont.truetype("arial.ttf", max(8, taille // 5))
        except Exception:
            f2 = ImageFont.load_default()
        draw.text((bx + bw // 2, by2 + bh // 2), symbole, fill="#ffffff",
                  anchor="mm", font=f2)

    images.append(img)

# Sauvegarde ICO multi-tailles
images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Icône créée : mathcalc.ico")
