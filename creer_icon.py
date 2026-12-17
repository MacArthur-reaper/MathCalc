#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Icône MathCalc - TRÈS VISIBLE et distinctive.
Style : fond dégradé violet-rose, grand symbole mathématique blanc (∫),
petite calculatrice verte, étoiles enfantines.
"""

from PIL import Image, ImageDraw, ImageFont

Tailles = [16, 32, 48, 64, 128, 256]
images = []

for taille in Tailles:
    img = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fond circulaire avec dégradé simulé (violet → rose)
    marge = max(1, taille // 12)
    draw.ellipse([marge, marge, taille - marge, taille - marge], fill="#7c3aed")  # violet
    # Cercle intérieur plus clair (rose)
    marge2 = max(3, taille // 6)
    draw.ellipse([marge2, marge2, taille - marge2, taille - marge2], fill="#a855f7")  # rose clair

    # Grand symbole mathématique blanc au centre
    try:
        font = ImageFont.truetype("arialbd.ttf", max(16, taille // 2))
    except Exception:
        try:
            font = ImageFont.truetype("arial.ttf", max(16, taille // 2))
        except Exception:
            font = ImageFont.load_default()
    symbole = "∫"
    bbox = draw.textbbox((0, 0), symbole, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text(((taille - tw) // 2, (taille - th) // 2 - 1), symbole, fill="#ffffff", font=font)

    # Petite calculatrice en bas à droite (verte)
    bs = max(5, taille // 4)
    bx = taille - bs - max(2, taille // 12)
    by = taille - bs - max(2, taille // 12)
    draw.rounded_rectangle([bx, by, bx + bs, by + bs], radius=max(2, bs // 5), fill="#10b981")
    # Boutons blancs
    bw2 = max(2, bs // 4)
    for i in range(2):
        for j in range(2):
            b2x = bx + max(1, bs // 8) + i * (bw2 + max(1, bs // 8))
            b2y = by + max(1, bs // 8) + j * (bw2 + max(1, bs // 8))
            draw.rectangle([b2x, b2y, b2x + bw2, b2y + bw2], fill="#ffffff")

    # Petites étoiles enfantines (jaunes) en haut à gauche
    etoile_taille = max(2, taille // 16)
    positions_etoiles = [
        (marge + 2, marge + 2),
        (taille - marge - etoile_taille - 2, marge + 2),
        (marge + 2, taille - marge - etoile_taille - 2),
    ]
    for ex, ey in positions_etoiles:
        draw.polygon([
            (ex + etoile_taille // 2, ey),
            (ex + etoile_taille, ey + etoile_taille),
            (ex, ey + etoile_taille // 2),
            (ex + etoile_taille // 2, ey + etoile_taille),
            (ex, ey + etoile_taille),
        ], fill="#fbbf24")  # jaune

    images.append(img)

images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Nouvelle icône MathCalc créée (violet/rose avec ∫ et étoiles)")
