#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculatrice Scientifique Complète
==================================

Une calculatrice scientifique interactive qui résout des problèmes
mathématiques et physiques tout en expliquant, en langage naturel (français),
chaque étape de la résolution.

Fonctionnalités :
    • Arithmétique et fonctions scientifiques (sin, cos, tan, log, ln, exp, …)
    • Résolution d'équations du 1er et 2nd degré (étapes détaillées)
    • Systèmes d'équations linéaires 2 × 2
    • Dérivées et intégrales (indéfinies et définies)
    • Opérations sur les matrices (addition, produit, déterminant, inverse, AX=B)
    • Conversions d'unités (longueur, masse, temps, température, énergie, …)
    • Constantes physiques (c, G, h, k, R, …)
    • Historique des calculs

Dépendances optionnelles :
    • sympy : calcul formel (équations, dérivées, intégrales, matrices)
              pip install sympy

Usage :
    python calculatrice_scientifique.py
"""

from __future__ import annotations

import ast
import math
import cmath
import re
from typing import Optional, Tuple, List, Union, Dict, Any
from fractions import Fraction

# ---------------------------------------------------------------------------
# Calcul formel optionnel (SymPy)
# ---------------------------------------------------------------------------
try:
    import sympy as sp
    HAS_SYMPY = True
except Exception:  # pragma: no cover - dépendance optionnelle
    HAS_SYMPY = False


class CalculatriceScientifique:
    """Calculatrice scientifique avec explications détaillées en français."""

    # ------------------------------------------------------------------
    # Constantes physiques (Système International)
    # ------------------------------------------------------------------
    CONSTANTES: Dict[str, float] = {
        "c": 299_792_458.0,            # vitesse de la lumière (m/s)
        "lumiere": 299_792_458.0,
        "g": 9.80665,                  # accélération de la pesanteur (m/s²)
        "pesanteur": 9.80665,
        "G": 6.67430e-11,              # constante de gravitation (m³·kg⁻¹·s⁻²)
        "h": 6.62607015e-34,           # constante de Planck (J·s)
        "planck": 6.62607015e-34,
        "k": 1.380649e-23,             # constante de Boltzmann (J/K)
        "boltzmann": 1.380649e-23,
        "e": 1.602176634e-19,          # charge élémentaire (C)
        "charge_elementaire": 1.602176634e-19,
        "Na": 6.02214076e23,           # nombre d'Avogadro (mol⁻¹)
        "avogadro": 6.02214076e23,
        "R": 8.314462618,              # constante des gaz parfaits (J·mol⁻¹·K⁻¹)
        "gaz": 8.314462618,
        "epsilon0": 8.8541878128e-12,  # permittivité du vide (F/m)
        "mu0": 1.25663706212e-6,       # perméabilité du vide (H/m)
        "atm": 101325.0,               # pression atmosphérique standard (Pa)
        "pi": math.pi,
        "euler": math.e,
    }

    # ------------------------------------------------------------------
    # Unités de longueur (référence : mètre)
    # ------------------------------------------------------------------
    UNITES_LONGUEUR: Dict[str, float] = {
        "nm": 1e-9, "µm": 1e-6, "um": 1e-6, "mm": 1e-3, "cm": 1e-2,
        "dm": 1e-1, "m": 1.0, "dam": 1e1, "hm": 1e2, "km": 1e3,
        "pouce": 0.0254, "pied": 0.3048, "yard": 0.9144, "mile": 1609.344,
    }

    # Unités de masse (référence : kilogramme)
    UNITES_MASSE: Dict[str, float] = {
        "mg": 1e-6, "cg": 1e-5, "dg": 1e-4, "g": 1e-3, "hg": 1e-2,
        "kg": 1.0, "t": 1e3, "tonne": 1e3, "livre": 0.45359237, "lb": 0.45359237,
        "once": 0.0283495231, "oz": 0.0283495231,
    }

    # Unités de temps (référence : seconde)
    UNITES_TEMPS: Dict[str, float] = {
        "ns": 1e-9, "µs": 1e-6, "us": 1e-6, "ms": 1e-3, "s": 1.0,
        "min": 60.0, "minute": 60.0, "h": 3600.0, "heure": 3600.0,
        "j": 86400.0, "jour": 86400.0,
    }

    def __init__(self) -> None:
        self.historique: List[str] = []
        self.mode_degres: bool = True  # True = degrés, False = radians
        self.dernier_resultat: Optional[float] = None

    # ==================================================================
    # Point d'entrée principal
    # ==================================================================
    def executer(self, entree: str) -> str:
        """Analyse l'entrée utilisateur et retourne la réponse expliquée."""
        entree = entree.strip()
        if not entree:
            return ""

        basse = entree.lower()

        # Commandes spéciales
        if basse in {"quit", "exit", "q"}:
            return "__QUIT__"
        if basse in {"help", "?", "aide"}:
            return self.aide()
        if basse in {"historique", "hist"}:
            return self.afficher_historique()
        if basse in {"effacer", "clear", "cls"}:
            self.historique.clear()
            return "Historique effacé."
        if basse in {"degres", "degres"}:
            self.mode_degres = True
            return "Mode actif : degrés."
        if basse in {"radians"}:
            self.mode_degres = False
            return "Mode actif : radians."

        try:
            # Détection du type de problème
            if (
                "=" in entree
                and not entree.startswith("convertir")
                and not basse.startswith(("systeme", "système"))
            ):
                return self.resoudre_equation(entree)
            if any(mot in basse for mot in {"derivee", "dérivée", "d/dx", "deriver"}):
                return self.calculer_derivee(entree)
            if "integrale" in basse or "intégrale" in basse or "∫" in entree:
                return self.calculer_integrale(entree)
            if basse.startswith("convertir") or "convertir" in basse:
                return self.convertir_unites(entree)
            if basse.startswith("constante") or "constante" in basse:
                return self.constante_physique(entree)
            if "matrice" in basse or "matrix" in basse:
                return self.operation_matrice(entree)
            if "systeme" in basse or "système" in basse:
                return self.resoudre_systeme(entree)

            # Par défaut : évaluation d'une expression
            return self.evaluer_expression(entree)

        except Exception as exc:  # pragma: no cover - affichage utilisateur
            return f"Erreur : {exc}. Tapez 'help' pour voir la syntaxe acceptée."

    # ==================================================================
    # Aide
    # ==================================================================
    def aide(self) -> str:
        return """
╔════════════════════════════════════════════════════════════════════╗
║  CALCULATRICE SCIENTIFIQUE - AIDE                                  ║
╠════════════════════════════════════════════════════════════════════╣
║                                                                    ║
║  1. Expression mathématique                                        ║
║     Exemples : 2 + 3 * 4, (5 + 2)^2, sin(30), log(100), sqrt(16)  ║
║                                                                    ║
║  2. Équation du 1er degré                                          ║
║     Exemples : 2x + 5 = 15, 3x - 7 = 2x + 4, x/2 + 3 = 8          ║
║                                                                    ║
║  3. Équation du 2nd degré                                          ║
║     Exemples : x^2 - 5x + 6 = 0, 2x^2 + 3x - 2 = 0, x^2 = 9       ║
║                                                                    ║
║  4. Système 2 × 2                                                  ║
║     Exemple  : 2x + 3y = 8 ; x - y = 1                             ║
║                                                                    ║
║  5. Dérivée                                                        ║
║     Exemples : derivee(x^2 + 3x + 2), derivee(sin(x))              ║
║                                                                    ║
║  6. Intégrale                                                      ║
║     Exemples : integrale(x^2), integrale(x^2, 0, 2)                ║
║                                                                    ║
║  7. Conversion d'unités                                            ║
║     Exemple  : convertir 100 cm en m                               ║
║                                                                    ║
║  8. Constante physique                                             ║
║     Exemple  : constante c, constante G                            ║
║                                                                    ║
║  9. Matrice                                                        ║
║     Exemple  : matrice [[1,2],[3,4]] * [[5,6],[7,8]]               ║
║                                                                    ║
║  Commandes : help / ? | degres | radians | historique | effacer   ║
║            : quit / exit                                           ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
        """.strip()

    def afficher_historique(self) -> str:
        if not self.historique:
            return "L'historique est vide."
        lignes = ["═══ HISTORIQUE ═══"] + self.historique + ["════════════════"]
        return "\n".join(lignes)

    # ==================================================================
    # Formatage des nombres
    # ==================================================================
    @staticmethod
    def _fmt(n: Union[int, float, complex, str]) -> str:
        if isinstance(n, complex):
            if abs(n.imag) < 1e-12:
                return CalculatriceScientifique._fmt(n.real)
            return f"({CalculatriceScientifique._fmt(n.real)} + {CalculatriceScientifique._fmt(n.imag)}i)"
        if isinstance(n, (int, float)):
            if abs(n) < 1e-12:
                return "0"
            if abs(n) >= 1e6 or (0 < abs(n) < 1e-4):
                return f"{n:.6g}"
            if float(n) == int(n):
                return str(int(n))
            return f"{n:.6g}".rstrip("0").rstrip(".")
        return str(n)

    @staticmethod
    def _nombre(n: Any) -> Optional[float]:
        """Convertit un nombre (sympy inclus) en float, ou None si impossible."""
        try:
            return float(sp.N(n))
        except Exception:
            return None

    @staticmethod
    def _normaliser(expr: str) -> str:
        """Prépare une expression pour sympy (puissances, multiplication implicite)."""
        expr = expr.replace("^", "**").replace("×", "*").replace("÷", "/")
        # Multiplication implicite : 2x -> 2*x, 2(x+1) -> 2*(x+1), (x+1)(x-1) -> (x+1)*(x-1)
        expr = re.sub(r"(\d)\s*([a-zA-Z])", r"\1*\2", expr)
        expr = re.sub(r"\)\s*\(", ")*(", expr)
        expr = re.sub(r"(\d)\s*\(", r"\1*(", expr)
        expr = re.sub(r"\)\s*([a-zA-Z])", r")*\1", expr)
        return expr

    def _extraire_expression(self, entree: str, mots_cles: set) -> Optional[str]:
        """Extrait l'expression mathématique après un mot-clé (entre parenthèses si présentes)."""
        basse = entree.lower()
        start = None
        for mc in mots_cles:
            idx = basse.find(mc.lower())
            if idx != -1:
                start = idx + len(mc)
                break
        if start is None:
            return None
        reste = entree[start:].strip()
        if not reste:
            return None
        if reste.startswith("("):
            fin = reste.rfind(")")
            if fin != -1:
                return reste[1:fin].strip()
            return reste[1:].strip()
        return reste

    # ==================================================================
    # Évaluation d'une expression simple
    # ==================================================================
    def evaluer_expression(self, entree: str) -> str:
        """Évalue une expression et explique les fonctions utilisées."""
        expr = entree

        replacements = {
            "^": "**",
            "×": "*", "÷": "/",
            "pi": "pi", "π": "pi",
            "e": "e",
            "sqrt": "sqrt", "√": "sqrt",
            "ln": "log",
        }
        for old, new in replacements.items():
            expr = expr.replace(old, new)

        contexte = {
            "sin": self._sin, "cos": self._cos, "tan": self._tan,
            "asin": self._asin, "acos": self._acos, "atan": self._atan,
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "log": math.log10, "ln": math.log, "log10": math.log10,
            "exp": math.exp, "sqrt": math.sqrt,
            "abs": abs, "fact": math.factorial, "factoriel": math.factorial,
            "pi": math.pi, "e": math.e,
            "ans": self.dernier_resultat if self.dernier_resultat is not None else 0,
        }
        contexte.update(self.CONSTANTES)

        try:
            resultat = eval(expr, {"__builtins__": {}}, contexte)
        except Exception as exc:
            # Tentative de correction simple : implied multiplication 2x -> 2*x
            expr2 = re.sub(r"(\d)([a-zA-Z])", r"\1*\2", entree)
            expr2 = expr2.replace("^", "**")
            try:
                resultat = eval(expr2, {"__builtins__": {}}, contexte)
                entree = expr2
            except Exception:
                raise ValueError(f"Impossible d'évaluer l'expression : {exc}")

        self.dernier_resultat = float(resultat) if isinstance(resultat, (int, float)) else None
        entree_affiche = entree.replace("**", "^")
        ligne = f"{entree_affiche} = {self._fmt(resultat)}"
        self.historique.append(ligne)
        return f"{entree_affiche} = {self._fmt(resultat)}"

    # ---- Fonctions trigonométriques avec mode degrés/radians ----
    def _to_rad(self, x: float) -> float:
        return math.radians(x) if self.mode_degres else x

    def _from_rad(self, x: float) -> float:
        return math.degrees(x) if self.mode_degres else x

    def _sin(self, x): return math.sin(self._to_rad(x))
    def _cos(self, x): return math.cos(self._to_rad(x))
    def _tan(self, x): return math.tan(self._to_rad(x))
    def _asin(self, x): return self._from_rad(math.asin(x))
    def _acos(self, x): return self._from_rad(math.acos(x))
    def _atan(self, x): return self._from_rad(math.atan(x))

    # ==================================================================
    # Résolution d'équation (1er et 2nd degré, puis formelle)
    # ==================================================================
    def resoudre_equation(self, entree: str) -> str:
        """Résout une équation (1er, 2nd degré ou plus) avec explications."""
        if not HAS_SYMPY:
            return ("La résolution d'équations formelles nécessite sympy. "
                    "Installez-la avec : pip install sympy")

        eq = self._normaliser(entree)
        if "=" not in eq:
            return "Ce n'est pas une équation (signe '=' manquant)."
        gauche, droite = eq.split("=", 1)

        try:
            expr_g = sp.sympify(gauche)
            expr_d = sp.sympify(droite)
        except Exception as exc:
            return f"Impossible de lire l'équation : {exc}"

        expr = sp.expand(expr_g - expr_d)
        symboles = list(expr.free_symbols)
        if not symboles:
            if sp.simplify(expr_g - expr_d) == 0:
                return "État : l'égalité est vérifiée (identité, vraie pour toute valeur)."
            return "État : l'égalité est fausse (aucune inconnue à résoudre)."

        var = symboles[0]
        nom_var = str(var)

        lignes: List[str] = []
        lignes.append(f"Résolution de l'équation : {entree}")
        lignes.append(f"Inconnue : {nom_var}")
        lignes.append("")
        lignes.append("Étape 1 : Regrouper tous les termes d'un même côté.")
        lignes.append(f"  {sp.sympify(gauche)} = {sp.sympify(droite)}")
        lignes.append(f"  ⇔ {expr} = 0")
        lignes.append("")

        poly = sp.Poly(expr, var)
        degre = poly.degree()

        if degre == 1:
            return self._equation_premier_degre(expr, var, lignes, entree)
        if degre == 2:
            return self._equation_second_degre(expr, var, lignes, entree)

        # Degré supérieur : résolution formelle
        lignes.append("Étape : résolution formelle (degré > 2).")
        solutions = sp.solve(sp.Eq(expr_g, expr_d), var, dict=True)
        if not solutions:
            lignes.append("Résultat : aucune solution trouvée.")
            res = "aucune solution"
        else:
            lignes.append("Résultat :")
            for s in solutions:
                lignes.append(f"  {nom_var} = {s[var]}")
            res = ", ".join(f"{nom_var}={s[var]}" for s in solutions)

        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    def _equation_premier_degre(
        self, expr: Any, var: Any, lignes: List[str], entree_orig: str
    ) -> str:
        """Résout ax + b = 0 et détaille les étapes."""
        a = expr.coeff(var, 1)
        b = expr.coeff(var, 0)
        a_f = self._nombre(a)
        b_f = self._nombre(b)

        lignes.append("Type : équation du premier degré (ax + b = 0).")
        lignes.append("")
        if a_f is None or b_f is None:
            lignes.append("Les coefficients ne sont pas purement numériques.")
            lignes.append(f"Résolution formelle : {var} = -({b}) / ({a})")
            try:
                sol = sp.solve(sp.Eq(expr, 0), var)[0]
                lignes.append(f"  → {var} = {sol}")
                res = f"{var} = {sol}"
            except Exception as exc:
                lignes.append(f"Erreur lors de la résolution : {exc}")
                res = "erreur"
            texte = "\n".join(lignes)
            self._enregistrer(entree_orig, texte, res)
            return texte

        lignes.append(f"Étape 2 : Isoler le terme en {var}.")
        lignes.append(f"  Soustraire {self._fmt(b_f)} des deux côtés de l'égalité.")
        lignes.append(f"  → {self._fmt(a_f)}{var} = {self._fmt(-b_f)}")
        lignes.append("")
        lignes.append(f"Étape 3 : Diviser par le coefficient de {var}.")
        lignes.append(f"  → {var} = {self._fmt(-b_f)} / {self._fmt(a_f)}")
        if abs(a_f) < 1e-12:
            if abs(b_f) < 1e-12:
                lignes.append("Résultat : l'équation est indéterminée (tous les réels sont solutions).")
                res = "tous les réels"
            else:
                lignes.append("Résultat : pas de solution (contradiction).")
                res = "aucune solution"
        else:
            x = -b_f / a_f
            lignes.append(f"  → {var} = {self._fmt(x)}")
            lignes.append("")
            lignes.append(f"Résultat : {var} = {self._fmt(x)}")
            res = f"{var} = {self._fmt(x)}"

        texte = "\n".join(lignes)
        self._enregistrer(entree_orig, texte, res)
        return texte

    def _equation_second_degre(
        self, expr: Any, var: Any, lignes: List[str], entree_orig: str
    ) -> str:
        """Résout ax² + bx + c = 0 et détaille les étapes."""
        a = expr.coeff(var, 2)
        b = expr.coeff(var, 1)
        c = expr.coeff(var, 0)
        a_f = self._nombre(a)
        b_f = self._nombre(b)
        c_f = self._nombre(c)

        lignes.append("Type : équation du second degré (ax² + bx + c = 0).")
        lignes.append("")
        lignes.append("Étape 1 : Identifier les coefficients.")
        lignes.append(f"  a = {self._fmt(a_f if a_f is not None else a)}")
        lignes.append(f"  b = {self._fmt(b_f if b_f is not None else b)}")
        lignes.append(f"  c = {self._fmt(c_f if c_f is not None else c)}")
        lignes.append("")

        if a_f is None or b_f is None or c_f is None or abs(a_f) < 1e-12:
            lignes.append("Ce n'est pas une équation du second degré à coefficients numériques.")
            try:
                solutions = sp.solve(sp.Eq(expr, 0), var, dict=True)
                lignes.append("Résolution formelle :")
                for s in solutions:
                    lignes.append(f"  {var} = {s[var]}")
                res = ", ".join(f"{var}={s[var]}" for s in solutions)
            except Exception as exc:
                lignes.append(f"Erreur : {exc}")
                res = "erreur"
            texte = "\n".join(lignes)
            self._enregistrer(entree_orig, texte, res)
            return texte

        lignes.append("Étape 2 : Calculer le discriminant Δ = b² - 4ac.")
        delta = b_f * b_f - 4 * a_f * c_f
        lignes.append(f"  Δ = ({self._fmt(b_f)})² - 4 × ({self._fmt(a_f)}) × ({self._fmt(c_f)})")
        lignes.append(f"  Δ = {self._fmt(b_f*b_f)} - ({self._fmt(4*a_f*c_f)})")
        lignes.append(f"  Δ = {self._fmt(delta)}")
        lignes.append("")

        if delta < -1e-12:
            lignes.append("Étape 3 : Δ < 0, donc pas de solution réelle.")
            lignes.append("  (Deux solutions complexes conjointes.)")
            racine = cmath.sqrt(delta)
            x1 = (-b_f - racine) / (2 * a_f)
            x2 = (-b_f + racine) / (2 * a_f)
            lignes.append(f"  x₁ = {self._fmt(x1)}")
            lignes.append(f"  x₂ = {self._fmt(x2)}")
            res = f"pas de solution réelle (x₁={self._fmt(x1)}, x₂={self._fmt(x2)})"
        elif abs(delta) < 1e-12:
            x = -b_f / (2 * a_f)
            lignes.append("Étape 3 : Δ = 0, donc une solution double.")
            lignes.append(f"  x = -b / (2a) = -({self._fmt(b_f)}) / (2 × {self._fmt(a_f)})")
            lignes.append(f"  x = {self._fmt(x)}")
            lignes.append("")
            lignes.append(f"Résultat : solution double {var} = {self._fmt(x)}")
            res = f"{var} = {self._fmt(x)} (double)"
        else:
            racine_delta = math.sqrt(delta)
            x1 = (-b_f - racine_delta) / (2 * a_f)
            x2 = (-b_f + racine_delta) / (2 * a_f)
            lignes.append("Étape 3 : Δ > 0, donc deux solutions réelles distinctes.")
            lignes.append(f"  x = (-b ± √Δ) / (2a)")
            lignes.append(f"  x₁ = ({self._fmt(-b_f)} - √{self._fmt(delta)}) / (2 × {self._fmt(a_f)}) = {self._fmt(x1)}")
            lignes.append(f"  x₂ = ({self._fmt(-b_f)} + √{self._fmt(delta)}) / (2 × {self._fmt(a_f)}) = {self._fmt(x2)}")
            lignes.append("")
            lignes.append(f"Résultat : x₁ = {self._fmt(x1)}  et  x₂ = {self._fmt(x2)}")
            res = f"x₁ = {self._fmt(x1)}, x₂ = {self._fmt(x2)}"

        texte = "\n".join(lignes)
        self._enregistrer(entree_orig, texte, res)
        return texte

    # ==================================================================
    # Système d'équations linéaires 2 × 2
    # ==================================================================
    def resoudre_systeme(self, entree: str) -> str:
        """Résout un système 2×2 de la forme 'a1x + b1y = c1 ; a2x + b2y = c2'."""
        if not HAS_SYMPY:
            return ("Le solveur de systèmes nécessite sympy. "
                    "Installez-la avec : pip install sympy")

        parties = [p.strip() for p in entree.replace("système", "").replace("systeme", "").split(";")]
        if len(parties) != 2:
            return "Syntaxe attendue : 2x + 3y = 8 ; x - y = 1"

        x, y = sp.symbols("x y")
        eqs = []
        for p in parties:
            if "=" not in p:
                return f"Équation invalide : {p}"
            g, d = p.split("=", 1)
            eqs.append(sp.Eq(sp.sympify(self._normaliser(g.strip())),
                             sp.sympify(self._normaliser(d.strip()))))

        sol = sp.solve(eqs, (x, y), dict=True)
        if not sol:
            return "Le système n'admet pas de solution unique."

        s = sol[0]
        lignes = ["Résolution du système d'équations :"]
        for p in parties:
            lignes.append(f"  {p}")
        lignes.append("")
        lignes.append("Méthode : résolution formelle par élimination / substitution.")
        lignes.append(f"Résultat : x = {self._fmt(s[x])}, y = {self._fmt(s[y])}")
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"x={s[x]}, y={s[y]}")
        return texte

    # ==================================================================
    # Dérivée
    # ==================================================================
    def calculer_derivee(self, entree: str) -> str:
        """Calcule une dérivée et explique la règle utilisée."""
        if not HAS_SYMPY:
            return ("La dérivation formelle nécessite sympy (pip install sympy).")

        expr_str = self._extraire_expression(entree, {"derivee", "dérivée", "deriver", "d/dx"})
        if expr_str is None:
            return "Syntaxe : derivee(expression)  ou  derivee expression"
        expr_str = self._normaliser(expr_str)

        x = sp.symbols("x")
        try:
            expr = sp.sympify(expr_str)
        except Exception:
            return f"Impossible de lire l'expression : {expr_str}"

        derivee = sp.diff(expr, x)

        lignes = [f"Dérivée de f(x) = {expr}"]
        lignes.append("")
        lignes.append("Règle appliquée : différentiation terme à terme.")
        lignes.append(f"f'(x) = d/dx[{expr}]")
        lignes.append(f"f'(x) = {derivee}")
        lignes.append("")
        # Détail terme à terme si polynôme
        try:
            poly = sp.Poly(expr, x)
            if poly.degree() <= 4:
                lignes.append("Détail :")
                for terme in poly.terms():
                    grad = terme[0][0]
                    coef = terme[1]
                    if grad == 0:
                        lignes.append(f"  • d/dx[{coef}] = 0  (constante)")
                    elif grad == 1:
                        lignes.append(f"  • d/dx[{coef}*x] = {coef}  (règle de la puissance)")
                    else:
                        nouvelles = coef * grad
                        lignes.append(f"  • d/dx[{coef}*x^{grad}] = {nouvelles}*x^{grad-1}  (règle de la puissance)")
        except Exception:
            pass
        lignes.append("")
        lignes.append(f"Résultat : f'(x) = {derivee}")

        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"f'(x) = {derivee}")
        return texte

    # ==================================================================
    # Intégrale
    # ==================================================================
    def calculer_integrale(self, entree: str) -> str:
        """Calcule une intégrale indéfinie ou définie."""
        if not HAS_SYMPY:
            return ("L'intégration formelle nécessite sympy (pip install sympy).")

        x = sp.symbols("x")
        contenu = self._extraire_expression(entree, {"integrale", "intégrale", "∫"})
        if contenu is None:
            return "Syntaxe : integrale(expression)  ou  integrale(expression, a, b)"
        parties = [p.strip() for p in contenu.split(",")]
        if not parties or not parties[0]:
            return "Syntaxe : integrale(expression)  ou  integrale(expression, a, b)"
        expr_str = self._normaliser(parties[0])
        a_str = parties[1] if len(parties) > 1 else None
        b_str = parties[2] if len(parties) > 2 else None

        try:
            expr = sp.sympify(expr_str)
        except Exception:
            return f"Impossible de lire l'expression : {expr_str}"

        primitive = sp.integrate(expr, x)

        lignes = [f"Intégrale de f(x) = {expr}"]
        lignes.append("")
        if a_str is None:
            lignes.append("Calcul de la primitive (intégrale indéfinie) :")
            lignes.append(f"  ∫ {expr} dx")
            lignes.append(f"  = {primitive} + C")
            lignes.append("")
            lignes.append("Où C est une constante d'intégration.")
            res = f"∫{expr}dx = {primitive} + C"
        else:
            try:
                a_val = sp.sympify(a_str)
                b_val = sp.sympify(b_str)
            except Exception:
                return "Les bornes d'intégration doivent être numériques."
            val_def = sp.integrate(expr, (x, a_val, b_val))
            lignes.append("Calcul de l'intégrale définie :")
            lignes.append(f"  ∫_{a_val}^{b_val} {expr} dx")
            lignes.append(f"  Primitive : F(x) = {primitive}")
            lignes.append(f"  Application du théorème fondamental : F({b_val}) - F({a_val})")
            lignes.append(f"  = {val_def}")
            lignes.append("")
            lignes.append(f"Résultat : {val_def}")
            res = f"∫_{a_val}^{b_val} = {val_def}"

        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    # ==================================================================
    # Opérations matricielles
    # ==================================================================
    def operation_matrice(self, entree: str) -> str:
        """Opérations sur matrices : addition, produit, déterminant, inverse, AX=B."""
        if not HAS_SYMPY:
            return ("Les opérations matricielles nécessitent sympy (pip install sympy).")

        nettoye = entree.replace("matrice", "").replace("matrix", "").strip()
        try:
            arbre = ast.parse(nettoye, mode="eval").body
            expr = self._eval_noeud_matrice(arbre)
        except Exception as exc:
            return f"Impossible d'interpréter l'opération matricielle : {exc}"

        lignes = [f"Opération matricielle : {nettoye}"]
        lignes.append("")
        if isinstance(expr, sp.MatrixBase):
            lignes.append(f"Résultat :\n{expr}")
        else:
            lignes.append(f"Résultat : {expr}")

        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, str(expr))
        return texte

    def _eval_noeud_matrice(self, node: ast.AST) -> Any:
        """Évalue un AST restreint, convertissant les listes de listes en matrices sympy."""
        if isinstance(node, ast.Expression):
            return self._eval_noeud_matrice(node.body)

        if isinstance(node, ast.List):
            elems = [self._eval_noeud_matrice(e) for e in node.elts]
            # Liste de listes de nombres -> matrice sympy
            if elems and all(isinstance(e, list) for e in elems):
                return sp.Matrix(elems)
            if elems and all(isinstance(e, sp.MatrixBase) for e in elems):
                return sp.Matrix(elems)  # empile les matrices en lignes (peu utilisé)
            return elems

        if isinstance(node, ast.Constant):
            return node.value

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self._eval_noeud_matrice(node.operand)

        if isinstance(node, ast.BinOp):
            gauche = self._eval_noeud_matrice(node.left)
            droite = self._eval_noeud_matrice(node.right)
            if isinstance(node.op, ast.Add):
                return gauche + droite
            if isinstance(node.op, ast.Sub):
                return gauche - droite
            if isinstance(node.op, ast.Mult):
                return gauche * droite
            if isinstance(node.op, ast.MatMult):  # @
                return gauche @ droite

        if isinstance(node, ast.Call):
            func = self._eval_noeud_matrice(node.func)
            args = [self._eval_noeud_matrice(a) for a in node.args]
            if func is sp.Matrix:
                return sp.Matrix(*args)
            return func(*args)

        if isinstance(node, ast.Attribute):
            valeur = self._eval_noeud_matrice(node.value)
            return getattr(valeur, node.attr)

        raise ValueError(f"Élément non pris en charge : {ast.dump(node)}")

    # ==================================================================
    # Conversion d'unités
    # ==================================================================
    def convertir_unites(self, entree: str) -> str:
        """Convertit une valeur d'une unité vers une autre."""
        m = re.search(r"convertir\s+([\d\.]+)\s*(\w+)\s+en\s*(\w+)", entree, re.IGNORECASE)
        if not m:
            return "Syntaxe : convertir <valeur> <unité_source> en <unité_cible>\nExemple : convertir 100 cm en m"

        valeur = float(m.group(1))
        src = m.group(2).lower()
        dst = m.group(3).lower()

        toutes: Dict[str, Tuple[str, float]] = {}
        toutes.update({k: ("longueur", v) for k, v in self.UNITES_LONGUEUR.items()})
        toutes.update({k: ("masse", v) for k, v in self.UNITES_MASSE.items()})
        toutes.update({k: ("temps", v) for k, v in self.UNITES_TEMPS.items()})

        if src not in toutes or dst not in toutes:
            return ("Unité non reconnue. Unités supportées :\n"
                    "  Longueur : nm, µm, mm, cm, dm, m, dam, hm, km, pouce, pied, yard, mile\n"
                    "  Masse : mg, cg, dg, g, hg, kg, t, livre, once\n"
                    "  Temps : ns, µs, ms, s, min, h, j")

        type_src, fact_src = toutes[src]
        type_dst, fact_dst = toutes[dst]

        if type_src != type_dst:
            return f"Impossible de convertir {src} ({type_src}) en {dst} ({type_dst})."

        resultat = valeur * fact_src / fact_dst

        lignes = [
            f"Conversion d'unités ({type_src}) :",
            f"  {valeur} {src}  →  ? {dst}",
            "",
            "Étape : résultat = valeur × (facteur source) / (facteur cible)",
            f"  = {valeur} × {fact_src} / {fact_dst}",
            f"  = {self._fmt(resultat)}",
            "",
            f"Résultat : {valeur} {src} = {self._fmt(resultat)} {dst}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"{valeur} {src} = {resultat} {dst}")
        return texte

    # ==================================================================
    # Constante physique
    # ==================================================================
    def constante_physique(self, entree: str) -> str:
        """Affiche une constante physique avec sa valeur et son unité."""
        m = re.search(r"constante\s+(\w+)", entree, re.IGNORECASE)
        if not m:
            noms = ", ".join(sorted(self.CONSTANTES.keys()))
            return f"Constantes disponibles : {noms}\nSyntaxe : constante <nom>"

        nom = m.group(1).lower()
        if nom not in self.CONSTANTES:
            return f"Constante '{nom}' inconnue. Tapez 'constante' pour voir la liste."

        valeur = self.CONSTANTES[nom]
        lignes = [
            f"Constante physique : {nom}",
            f"  Valeur : {valeur}",
            "",
            f"Résultat : {nom} = {self._fmt(valeur)}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"{nom} = {valeur}")
        return texte

    # ==================================================================
    # Enregistrement dans l'historique
    # ==================================================================
    def _enregistrer(self, entree: str, explication: str, resultat: str) -> None:
        self.historique.append(f"> {entree}")
        self.historique.append(f"  ↳ {resultat}")
        self.historique.append("")


def main() -> None:
    calc = CalculatriceScientifique()
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║  CALCULATRICE SCIENTIFIQUE (version française)                ║")
    print("║  Tapez 'help' ou '?' pour l'aide, 'quit' pour quitter.        ║")
    print("╚═══════════════════════════════════════════════════════════════╝")
    if not HAS_SYMPY:
        print("  [Info] sympy non installé : certaines fonctions avancées seront limitées.")
        print("         Installez-le avec : pip install sympy")
        print()

    while True:
        try:
            entree = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print("\nAu revoir !")
            break

        reponse = calc.executer(entree)
        if reponse == "__QUIT__":
            print("Au revoir !")
            break
        if reponse:
            print(reponse)


if __name__ == "__main__":
    main()
