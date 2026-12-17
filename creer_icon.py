#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Création d'une icône MathCalc professionnelle et enfantine (6+ ans).
Style : calculatrice 3D colorée, écran souriant, boutons multicolores vifs.
"""

from PIL import Image, ImageDraw, ImageFont

Tailles = [16, 32, 48, 64, 128, 256]
images = []

for taille in Tailles:
    img = Image.new("RGBA", (taille, taille), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fond dégradé simulé : boîtier principal arrondi
    marge = max(2, taille // 10)
    boitier = [marge, marge, taille - marge, taille - marge]
    draw.rounded_rectangle(boitier, radius=max(6, taille // 6), fill="#6366f1")

    # Ombre portée pour effet 3D
    ombre = [marge + 2, marge + 2, taille - marge, taille - marge]
    draw.rounded_rectangle(ombre, radius=max(6, taille // 6), fill="#4f46e5")

    # Redessiner le boîtier par-dessus pour laisser l'ombre en bas à droite
    draw.rounded_rectangle(boitier, radius=max(6, taille // 6), fill="#6366f1")

    # Écran (en haut, plus grand et lumineux)
    screen_marge = max(4, taille // 8)
    ecran_haut = marge + max(2, taille // 12)
    ecran = [screen_marge, ecran_haut, taille - screen_marge, taille // 3 + marge]
    draw.rounded_rectangle(ecran, radius=max(4, taille // 16), fill="#bfdbfe")

    # Visage souriant sur l'écran (attire les enfants)
    cx = taille // 2
    cy = ecran_haut + (taille // 3 + marge - ecran_haut) // 2
    rayon_oeil = max(2, taille // 24)
    oeil_g = (cx - taille // 8, cy - taille // 24)
    oeil_d = (cx + taille // 8, cy - taille // 24)
    draw.ellipse([oeil_g[0]-rayon_oeil, oeil_g[1]-rayon_oeil, oeil_g[0]+rayon_oeil, oeil_g[1]+rayon_oeil], fill="#1e40af")
    draw.ellipse([oeil_d[0]-rayon_oeil, oeil_d[1]-rayon_oeil, oeil_d[0]+rayon_oeil, oeil_d[1]+rayon_oeil], fill="#1e40af")
    # Sourire
    rayon_sourire = max(3, taille // 10)
    draw.arc([cx - rayon_sourire, cy, cx + rayon_sourire, cy + rayon_sourire], start=200, end=340, fill="#1e40af", width=max(2, taille // 20))

    # Boutons colorés (3 rangées x 2 colonnes) en bas, très vifs
    bw = max(5, (taille - 4 * marge) // 3)
    bh = bw
    start_y = taille - marge - 3 * bh - 2 * marge

    boutons = [
        # (x, y, couleur, symbole)
        (marge, start_y, "#ef4444", "+"),
        (marge + bw + marge, start_y, "#10b981", "-"),
        (marge + 2 * (bw + marge), start_y, "#f59e0b", "×"),
        (marge, start_y + bh + marge, "#3b82f6", "÷"),
        (marge + bw + marge, start_y + bh + marge, "#8b5cf6", "="),
        (marge + 2 * (bw + marge), start_y + bh + marge, "#ec4899", "?"),
        (marge, start_y + 2 * (bh + marge), "#06b6d4", "√"),
        (marge + bw + marge, start_y + 2 * (bh + marge), "#84cc16", "%"),
    ]
    for bx, by2, couleur, symbole in boutons:
        draw.rounded_rectangle([bx, by2, bx + bw, by2 + bh], radius=max(4, taille // 14), fill=couleur)
        try:
            f2 = ImageFont.truetype("arial.ttf", max(7, taille // 7))
        except Exception:
            f2 = ImageFont.load_default()
        # Texte centré avec contour blanc épais pour lisibilité
        bbox = draw.textbbox((0, 0), symbole, font=f2)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = bx + (bw - tw) // 2
        ty = by2 + (bh - th) // 2 - 1
        # Contour blanc
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx != 0 or dy != 0:
                    draw.text((tx + dx, ty + dy), symbole, fill="#ffffff", font=f2)
        draw.text((tx, ty), symbole, fill="#000000", font=f2)

    images.append(img)

# Sauvegarde ICO multi-tailles
images[0].save("mathcalc.ico", format="ICO",
               sizes=[(im.width, im.height) for im in images])
print("Nouvelle icône créée : mathcalc.ico")
