# 🧮 MathCalc - Calculatrice Scientifique Avancée

Application desktop complète, moderne et facile d'utilisation pour résoudre des problèmes de mathématiques, statistiques et physique, avec explications détaillées en français à chaque étape.

## ✨ Fonctionnalités

| Domaine | Ce que vous pouvez faire |
|---------|-------------------------|
| **🧮 Calculatrice** | Expressions, équations 1er/2nd degré (discriminant Δ), dérivées, intégrales (indéfinies et définies) |
| **📈 Graphiques** | Tracé de fonctions f(x) en 2D avec repères et grille |
| **📊 Statistiques** | Moyenne, médiane, variance, écart-type, régression linéaire, lois binomiale et normale |
| **🔢 Maths avancées** | Systèmes linéaires n×n, matrices (déterminant, inverse, rang, valeurs propres, trace) |
| **⚛️ Physique** | Cinématique (MRU, MRUA, projectile, pendule), dynamique (forces, énergies, travail, puissance), quantique (boîte 1D, oscillateur, hydrogène, Heisenberg), ondes et énergie (Doppler, interférence, rendement, Joule, thermique) |

## 🚀 Installation rapide

### Option 1 : Exécutable Windows (recommandé)
1. Téléchargez `MathCalc.exe` depuis les [Releases](https://github.com/VOTRE-USERNAME/MathCalc/releases)
2. Double-cliquez pour lancer — aucune installation requise

### Option 2 : Depuis le code source
```bash
# Cloner le dépôt
git clone https://github.com/VOTRE-USERNAME/MathCalc.git
cd MathCalc

# Installer les dépendances
pip install sympy numpy matplotlib

# Lancer l'application
python MathCalc.py
```

## 📦 Structure du projet

```
MathCalc/
├── MathCalc.py          # Code source principal (application complète)
├── creer_icon.py        # Générateur d'icône
├── mathcalc.ico         # Icône de l'application
├── MathCalc.exe         # Exécutable Windows (dans dist/)
├── MathCalc.spec        # Fichier de configuration PyInstaller
├── README.md            # Ce fichier
└── .gitignore           # Fichiers à ignorer par Git
```

## 🖼️ Icône

L'icône a été spécialement conçue pour être :
- **Professionnelle** : style calculatrice 3D moderne
- **Enfantine (6+ ans)** : couleurs vives, formes arrondies, boutons multicolores
- **Attrayante** : design clair qui donne envie de cliquer

## 🛠️ Technologies

- Python 3.15+
- Tkinter (interface graphique)
- SymPy (calcul formel)
- NumPy (calcul numérique)
- Matplotlib (graphiques)
- PyInstaller (exécutable)

## 📄 Licence

MIT License — libre d'utilisation et de modification.

## 🤝 Contribuer

Les contributions sont les bienvenues ! Ouvrez une issue ou soumettez une pull request.

---

**MathCalc** — Rendre les mathématiques et la physique accessibles à tous, de 6 à 99 ans. 🧮✨
