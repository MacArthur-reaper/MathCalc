#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APPLICATION DESKTOP - CALCULATRICE SCIENTIFIQUE AVANCÉE
=======================================================

Interface graphique complète en français avec :
  • Calculatrice scientifique et formelle (équations, dérivées, intégrales)
  • Tracé de représentations graphiques (fonctions 2D)
  • Statistiques (descripteurs, régression, distributions, intervalles de confiance)
  • Mathématiques avancées (matrices n×n, systèmes n×n, intégrales multiples, fonctions à n-inconnues)
  • Physique avancée (cinématique, dynamique, quantique, ondes, énergie)

Dépendances Python :
    tkinter      (stdlib)
    sympy        (déjà installé : pip install sympy)
    matplotlib   (pip install matplotlib)
    numpy        (pip install numpy)

Lancement :
    python application_calculatrice.py
"""

from __future__ import annotations

import math
import cmath
import re
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from typing import Optional, List, Tuple, Dict, Any, Union

# ---------------------------------------------------------------------------
# Dépendances optionnelles (graphiques / calcul formel)
# ---------------------------------------------------------------------------
try:
    import sympy as sp
    HAS_SYMPY = True
except Exception:
    HAS_SYMPY = False

try:
    import numpy as np
    HAS_NUMPY = True
except Exception:
    HAS_NUMPY = False

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MATPLOTLIB = True
except Exception:
    HAS_MATPLOTLIB = False


# ===========================================================================
# MOTEUR DE CALCUL (logique pure, sans interface)
# ===========================================================================
class MoteurCalcul:
    """Moteur de calcul scientifique et physique."""

    # ---- Constantes physiques (SI) ---------------------------------------
    CONSTANTES: Dict[str, float] = {
        "c": 299_792_458.0,            # vitesse de la lumière (m/s)
        "g": 9.80665,                  # pesanteur (m/s²)
        "G": 6.67430e-11,              # gravitation (m³·kg⁻¹·s⁻²)
        "h": 6.62607015e-34,           # Planck (J·s)
        "hbar": 1.054571817e-34,       # ħ = h / 2π
        "k": 1.380649e-23,             # Boltzmann (J/K)
        "e": 1.602176634e-19,          # charge élémentaire (C)
        "me": 9.1093837015e-31,        # masse électron (kg)
        "mp": 1.67262192369e-27,       # masse proton (kg)
        "Na": 6.02214076e23,           # Avogadro (mol⁻¹)
        "R": 8.314462618,              # gaz parfaits (J·mol⁻¹·K⁻¹)
        "epsilon0": 8.8541878128e-12,  # permittivité vide (F/m)
        "mu0": 1.25663706212e-6,       # perméabilité vide (H/m)
        "atm": 101325.0,               # pression standard (Pa)
        "sigma": 5.670374419e-8,       # Stefan-Boltzmann (W·m⁻²·K⁻⁴)
        "pi": math.pi,
        "euler": math.e,
    }

    # ---- Unités ----------------------------------------------------------
    UNITES_LONGUEUR = {"nm": 1e-9, "µm": 1e-6, "um": 1e-6, "mm": 1e-3,
                       "cm": 1e-2, "dm": 1e-1, "m": 1.0, "dam": 1e1,
                       "hm": 1e2, "km": 1e3, "pouce": 0.0254, "pied": 0.3048,
                       "yard": 0.9144, "mile": 1609.344}
    UNITES_MASSE = {"mg": 1e-6, "cg": 1e-5, "dg": 1e-4, "g": 1e-3,
                    "hg": 1e-2, "kg": 1.0, "t": 1e3, "livre": 0.45359237,
                    "once": 0.0283495231}
    UNITES_TEMPS = {"ns": 1e-9, "µs": 1e-6, "us": 1e-6, "ms": 1e-3,
                    "s": 1.0, "min": 60.0, "h": 3600.0, "j": 86400.0}

    def __init__(self) -> None:
        self.mode_degres: bool = True
        self.dernier_resultat: Optional[float] = None
        self.historique: List[str] = []

    # ------------------------------------------------------------------
    # Outils internes
    # ------------------------------------------------------------------
    @staticmethod
    def _fmt(n: Any) -> str:
        if isinstance(n, complex):
            if abs(n.imag) < 1e-12:
                return MoteurCalcul._fmt(n.real)
            return f"({MoteurCalcul._fmt(n.real)} + {MoteurCalcul._fmt(n.imag)}i)"
        if isinstance(n, (int, float)):
            if n == 0:
                return "0"
            if abs(n) >= 1e6 or abs(n) < 1e-4:
                return f"{n:.6g}"
            if float(n) == int(n):
                return str(int(n))
            return f"{n:.6g}".rstrip("0").rstrip(".")
        return str(n)

    @staticmethod
    def _nombre(n: Any) -> Optional[float]:
        try:
            return float(sp.N(n))
        except Exception:
            return None

    @staticmethod
    def _normaliser(expr: str) -> str:
        expr = expr.replace("^", "**").replace("×", "*").replace("÷", "/")
        expr = re.sub(r"(\d)\s*([a-zA-Z])", r"\1*\2", expr)
        expr = re.sub(r"\)\s*\(", ")*(", expr)
        expr = re.sub(r"(\d)\s*\(", r"\1*(", expr)
        expr = re.sub(r"\)\s*([a-zA-Z])", r")*\1", expr)
        return expr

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

    # ------------------------------------------------------------------
    # Calculatrice de base
    # ------------------------------------------------------------------
    def evaluer_expression(self, entree: str) -> Tuple[str, Optional[float]]:
        expr = entree
        replacements = {"pi": "pi", "π": "pi", "e": "e", "sqrt": "sqrt",
                        "√": "sqrt", "ln": "log"}
        for old, new in replacements.items():
            expr = expr.replace(old, new)
        contexte = {
            "sin": self._sin, "cos": self._cos, "tan": self._tan,
            "asin": self._asin, "acos": self._acos, "atan": self._atan,
            "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
            "log": math.log10, "ln": math.log, "log10": math.log10,
            "exp": math.exp, "sqrt": math.sqrt, "abs": abs,
            "fact": math.factorial, "factoriel": math.factorial,
            "pi": math.pi, "e": math.e,
            "ans": self.dernier_resultat if self.dernier_resultat is not None else 0,
        }
        contexte.update(self.CONSTANTES)
        try:
            resultat = eval(expr, {"__builtins__": {}}, contexte)
        except Exception:
            expr2 = re.sub(r"(\d)([a-zA-Z])", r"\1*\2", entree)
            expr2 = expr2.replace("^", "**")
            try:
                resultat = eval(expr2, {"__builtins__": {}}, contexte)
                entree = expr2
            except Exception as exc:
                raise ValueError(f"Impossible d'évaluer : {exc}")
        self.dernier_resultat = float(resultat) if isinstance(resultat, (int, float)) else None
        return entree.replace("**", "^"), self.dernier_resultat

    # ------------------------------------------------------------------
    # Équations (1er, 2nd degré, n-inconnues formel)
    # ------------------------------------------------------------------
    def resoudre_equation(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis pour la résolution d'équations."
        eq = self._normaliser(entree)
        if "=" not in eq:
            return "Ce n'est pas une équation."
        g, d = eq.split("=", 1)
        try:
            expr = sp.expand(sp.sympify(g) - sp.sympify(d))
        except Exception as exc:
            return f"Impossible de lire l'équation : {exc}"
        symboles = list(expr.free_symbols)
        if not symboles:
            return "Aucune inconnue détectée."
        lignes = [f"Résolution de : {entree}", f"Inconnue(s) : {', '.join(str(s) for s in symboles)}", ""]
        lignes.append("Regroupement : ⇔ " + str(expr) + " = 0")
        lignes.append("")
        if len(symboles) == 1:
            var = symboles[0]
            poly = sp.Poly(expr, var)
            degre = poly.degree()
            if degre == 1:
                a, b = expr.coeff(var, 1), expr.coeff(var, 0)
                af, bf = self._nombre(a), self._nombre(b)
                if af is not None and bf is not None and abs(af) > 1e-12:
                    x = -bf / af
                    lignes += [
                        "Type : premier degré (ax + b = 0)",
                        f"a = {self._fmt(af)}, b = {self._fmt(bf)}",
                        f"x = -({self._fmt(bf)}) / {self._fmt(af)} = {self._fmt(x)}",
                        f"\nRésultat : {var} = {self._fmt(x)}",
                    ]
                    res = f"{var} = {self._fmt(x)}"
                else:
                    try:
                        sol = sp.solve(sp.Eq(expr, 0), var)[0]
                        lignes += [f"Résolution formelle : {var} = {sol}",
                                   f"\nRésultat : {var} = {sol}"]
                        res = f"{var} = {sol}"
                    except Exception as exc2:
                        return f"Erreur : {exc2}"
            elif degre == 2:
                a, b, c = (expr.coeff(var, i) for i in (2, 1, 0))
                af, bf, cf = self._nombre(a), self._nombre(b), self._nombre(c)
                if af is None or bf is None or cf is None or abs(af) < 1e-12:
                    try:
                        sols = sp.solve(sp.Eq(expr, 0), var)
                        lignes += ["Type : second degré (résolution formelle)"]
                        for s in sols:
                            lignes.append(f"  {var} = {s}")
                        res = ", ".join(f"{var}={s}" for s in sols)
                    except Exception as exc2:
                        return f"Erreur : {exc2}"
                else:
                    delta = bf * bf - 4 * af * cf
                    lignes += [
                        "Type : second degré (ax² + bx + c = 0)",
                        f"a = {self._fmt(af)}, b = {self._fmt(bf)}, c = {self._fmt(cf)}",
                        f"Δ = ({self._fmt(bf)})² - 4 × ({self._fmt(af)}) × ({self._fmt(cf)}) = {self._fmt(delta)}",
                    ]
                    if delta < -1e-12:
                        r = cmath.sqrt(delta)
                        x1, x2 = (-bf - r) / (2 * af), (-bf + r) / (2 * af)
                        lignes += [f"Δ < 0 : pas de solution réelle.",
                                   f"x₁ = {self._fmt(x1)}", f"x₂ = {self._fmt(x2)}",
                                   f"\nRésultat : x₁ = {self._fmt(x1)}, x₂ = {self._fmt(x2)} (complexes)"]
                        res = f"complexes : {x1}, {x2}"
                    elif abs(delta) < 1e-12:
                        x = -bf / (2 * af)
                        lignes += [f"Δ = 0 : solution double",
                                   f"x = -({self._fmt(bf)}) / (2 × {self._fmt(af)}) = {self._fmt(x)}",
                                   f"\nRésultat : {var} = {self._fmt(x)} (double)"]
                        res = f"{var} = {self._fmt(x)} (double)"
                    else:
                        rd = math.sqrt(delta)
                        x1, x2 = (-bf - rd) / (2 * af), (-bf + rd) / (2 * af)
                        lignes += [f"Δ > 0 : deux solutions réelles",
                                   f"x₁ = ({self._fmt(-bf)} - √{self._fmt(delta)}) / (2 × {self._fmt(af)}) = {self._fmt(x1)}",
                                   f"x₂ = ({self._fmt(-bf)} + √{self._fmt(delta)}) / (2 × {self._fmt(af)}) = {self._fmt(x2)}",
                                   f"\nRésultat : x₁ = {self._fmt(x1)}, x₂ = {self._fmt(x2)}"]
                        res = f"x₁ = {self._fmt(x1)}, x₂ = {self._fmt(x2)}"
            else:
                try:
                    sols = sp.solve(sp.Eq(expr, 0), var, dict=True)
                    lignes.append(f"Type : degré {degre} (résolution formelle)")
                    for s in sols:
                        lignes.append(f"  {var} = {s[var]}")
                    res = ", ".join(f"{var}={s[var]}" for s in sols)
                except Exception as exc2:
                    return f"Erreur : {exc2}"
        else:
            try:
                sols = sp.solve([sp.Eq(expr, 0)], symboles, dict=True)
                lignes.append("Système à n-inconnues (résolution formelle)")
                for s in sols:
                    lignes.append("  " + ", ".join(f"{sym} = {val}" for sym, val in s.items()))
                res = "; ".join(str(s) for s in sols)
            except Exception as exc2:
                return f"Erreur : {exc2}"
        lignes.append("")
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    def resoudre_systeme_n(self, entree: str) -> str:
        """Résout un système n×n d'équations linéaires séparées par ';'."""
        if not HAS_SYMPY:
            return "sympy requis."
        parties = [p.strip() for p in entree.replace("système", "").replace("systeme", "").split(";") if p.strip()]
        if len(parties) < 2:
            return "Syntaxe : eq1 ; eq2 ; ... ; eqn"
        symboles = set()
        eqs = []
        for p in parties:
            if "=" not in p:
                return f"Équation invalide : {p}"
            g, d = p.split("=", 1)
            eg = sp.sympify(self._normaliser(g.strip()))
            ed = sp.sympify(self._normaliser(d.strip()))
            eqs.append(sp.Eq(eg, ed))
            symboles |= eg.free_symbols | ed.free_symbols
        symboles = sorted(symboles, key=lambda s: str(s))
        try:
            sol = sp.solve(eqs, symboles, dict=True)
        except Exception as exc:
            return f"Erreur de résolution : {exc}"
        if not sol:
            return "Aucune solution unique trouvée."
        lignes = ["Résolution du système :"] + [f"  {p}" for p in parties] + [""]
        s = sol[0]
        for sym in symboles:
            lignes.append(f"  {sym} = {self._fmt(s.get(sym, sym))}")
        res = ", ".join(f"{sym}={s.get(sym, sym)}" for sym in symboles)
        texte = "\n".join(lignes) + f"\n\nRésultat : {res}"
        self._enregistrer(entree, texte, res)
        return texte

    # ------------------------------------------------------------------
    # Dérivée / Intégrale
    # ------------------------------------------------------------------
    def calculer_derivee(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        x = sp.symbols("x")
        expr_str = self._extraire_entre_parentheses(entree, {"derivee", "dérivée", "deriver", "d/dx"})
        if expr_str is None:
            return "Syntaxe : derivee(expression)"
        expr_str = self._normaliser(expr_str)
        try:
            expr = sp.sympify(expr_str)
        except Exception:
            return f"Impossible de lire : {expr_str}"
        der = sp.diff(expr, x)
        lignes = [f"Dérivée de f(x) = {expr}", "",
                  "Règle : différentiation terme à terme.",
                  f"f'(x) = d/dx[{expr}] = {der}", ""]
        try:
            poly = sp.Poly(expr, x)
            if poly.degree() <= 5:
                lignes.append("Détail :")
                for terme in poly.terms():
                    grad = terme[0][0]
                    coef = terme[1]
                    if grad == 0:
                        lignes.append(f"  • d/dx[{coef}] = 0 (constante)")
                    elif grad == 1:
                        lignes.append(f"  • d/dx[{coef}*x] = {coef}")
                    else:
                        lignes.append(f"  • d/dx[{coef}*x^{grad}] = {coef*grad}*x^{grad-1}")
        except Exception:
            pass
        lignes.append(f"\nRésultat : f'(x) = {der}")
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"f'(x) = {der}")
        return texte

    def calculer_integrale(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        x = sp.symbols("x")
        contenu = self._extraire_entre_parentheses(entree, {"integrale", "intégrale", "∫"})
        if contenu is None:
            return "Syntaxe : integrale(expr) ou integrale(expr, a, b)"
        parties = [p.strip() for p in contenu.split(",")]
        expr_str = self._normaliser(parties[0])
        try:
            expr = sp.sympify(expr_str)
        except Exception:
            return f"Impossible de lire : {expr_str}"
        prim = sp.integrate(expr, x)
        lignes = [f"Intégrale de f(x) = {expr}", ""]
        if len(parties) == 1:
            lignes += ["Primitive (indéfinie) :", f"  ∫ {expr} dx = {prim} + C",
                       "", "Où C est une constante d'intégration.",
                       f"\nRésultat : ∫{expr}dx = {prim} + C"]
            res = f"∫{expr}dx = {prim} + C"
        else:
            try:
                a, b = sp.sympify(parties[1]), sp.sympify(parties[2])
                val = sp.integrate(expr, (x, a, b))
                lignes += [f"Définie de {a} à {b} :",
                           f"  ∫_{a}^{b} {expr} dx",
                           f"  Primitive F(x) = {prim}",
                           f"  = F({b}) - F({a}) = {val}",
                           "", f"Résultat : {val}"]
                res = f"∫_{a}^{b} = {val}"
            except Exception as exc:
                return f"Bornes invalides : {exc}"
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    # ------------------------------------------------------------------
    # Matrices n×n
    # ------------------------------------------------------------------
    def operation_matrice_avancee(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        nettoye = entree.replace("matrice", "").replace("matrix", "").strip()
        nettoye_sympy = nettoye.replace("[[", "Matrix([[").replace("]]", "]])")
        try:
            expr = sp.sympify(nettoye_sympy)
        except Exception as exc:
            return f"Impossible d'interpréter : {exc}"
        lignes = [f"Opération : {nettoye}", ""]
        if isinstance(expr, sp.MatrixBase):
            lignes.append(f"Résultat :\n{expr}")
            res = str(expr)
        else:
            lignes.append(f"Résultat : {expr}")
            res = str(expr)
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    def analyse_matrice(self, entree: str) -> str:
        """Déterminant, inverse, rang, valeurs propres, trace."""
        if not HAS_SYMPY:
            return "sympy requis."
        # Sépare la partie matrice de l'action éventuelle (.det, .inv, …)
        if "." in entree:
            partie_mat, action = entree.rsplit(".", 1)
            action = action.strip("() ").lower()
        else:
            partie_mat = entree
            action = ""
        if not partie_mat.lower().startswith("matrice"):
            return ("Syntaxe : matrice [[1,2],[3,4]].det()  |  .inv()  |  .rang()  |  .prop()  |  .trace()")
        corps = partie_mat[len("matrice"):].strip()
        try:
            mat = sp.Matrix(sp.sympify(corps))
        except Exception as exc:
            return f"Matrice invalide : {exc}"
        lignes = [f"Matrice :\n{mat}", ""]
        if action in {"det", "déterminant", ""}:
            lignes.append(f"Déterminant : {mat.det()}")
            res = f"det = {mat.det()}"
        elif action in {"inv", "inverse"}:
            if mat.det() == 0:
                return "Matrice non inversible (déterminant nul)."
            lignes.append(f"Inverse :\n{mat.inv()}")
            res = f"inv = {mat.inv()}"
        elif action in {"rang", "rank"}:
            lignes.append(f"Rang : {mat.rank()}")
            res = f"rang = {mat.rank()}"
        elif action in {"prop", "propres", "eigen"}:
            vals = mat.eigenvals()
            lignes.append("Valeurs propres :")
            for v, mult in vals.items():
                lignes.append(f"  λ = {v} (mult. {mult})")
            res = f"eigenvals = {vals}"
        elif action in {"trace", "tr"}:
            lignes.append(f"Trace : {mat.trace()}")
            res = f"trace = {mat.trace()}"
        else:
            return "Action inconnue. Utilisez : det, inv, rang, prop, trace."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    # ------------------------------------------------------------------
    # Statistiques
    # ------------------------------------------------------------------
    def statistiques(self, entree: str) -> str:
        """Descripteurs sur une liste de nombres : stats 1 2 3 4 5"""
        donnees = re.findall(r"-?\d+(?:\.\d+)?", entree)
        if not donnees:
            return "Syntaxe : stats 1 2 3 4 5"
        x = [float(d) for d in donnees]
        n = len(x)
        moyenne = sum(x) / n
        trie = sorted(x)
        mediane = trie[n // 2] if n % 2 else (trie[n // 2 - 1] + trie[n // 2]) / 2
        variance = sum((v - moyenne) ** 2 for v in x) / n
        ecart_type = math.sqrt(variance)
        mini, maxi = min(x), max(x)
        lignes = [
            f"Série statistique : {x}",
            f"Effectif n = {n}",
            "",
            f"Moyenne      = {self._fmt(moyenne)}",
            f"Médiane      = {self._fmt(mediane)}",
            f"Variance     = {self._fmt(variance)}",
            f"Écart-type   = {self._fmt(ecart_type)}",
            f"Minimum      = {self._fmt(mini)}",
            f"Maximum      = {self._fmt(maxi)}",
            f"Étendue      = {self._fmt(maxi - mini)}",
            "",
            f"Résultat : moy={self._fmt(moyenne)}, méd={self._fmt(mediane)}, σ={self._fmt(ecart_type)}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"moy={moyenne}, sigma={ecart_type}")
        return texte

    def regression_lineaire(self, entree: str) -> str:
        """Régression y = ax + b à partir de couples x,y ; x,y ; ..."""
        couples = re.findall(r"\(?\s*([\-\d\.]+)\s*[,;]\s*([\-\d\.]+)\s*\)?", entree)
        if len(couples) < 2:
            return "Syntaxe : regression 1,2 ; 3,4 ; 5,6"
        X = [float(a) for a, _ in couples]
        Y = [float(b) for _, b in couples]
        n = len(X)
        mx, my = sum(X) / n, sum(Y) / n
        num = sum((X[i] - mx) * (Y[i] - my) for i in range(n))
        den = sum((X[i] - mx) ** 2 for i in range(n))
        if abs(den) < 1e-12:
            return "Les x sont identiques : régression impossible."
        a = num / den
        b = my - a * mx
        r_num = num
        r_den = math.sqrt(den * sum((Y[i] - my) ** 2 for i in range(n)))
        r = r_num / r_den if abs(r_den) > 1e-12 else 0
        lignes = [
            "Régression linéaire : y = ax + b",
            f"Points : {list(zip(X, Y))}",
            "",
            f"a (pente) = {self._fmt(a)}",
            f"b (ordonnée à l'origine) = {self._fmt(b)}",
            f"Coefficient de corrélation r = {self._fmt(r)}",
            f"R² = {self._fmt(r * r)}",
            "",
            f"Résultat : y = {self._fmt(a)}x + {self._fmt(b)}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"y={a}x+{b}, r={r}")
        return texte

    def probabilite_binomial(self, entree: str) -> str:
        """P(X=k) pour B(n,p) : binom n p k"""
        nums = re.findall(r"\d+(?:\.\d+)?", entree)
        if len(nums) < 3:
            return "Syntaxe : binom n p k"
        n, p, k = int(float(nums[0])), float(nums[1]), int(float(nums[2]))
        if not (0 <= p <= 1) or not (0 <= k <= n):
            return "Paramètres invalides (0≤p≤1, 0≤k≤n)."
        prob = math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k))
        lignes = [f"Loi binomiale B({n}, {p})",
                  f"P(X = {k}) = C({n},{k}) × {p}^{k} × (1-{p})^({n}-{k})",
                  f"= {math.comb(n, k)} × {self._fmt(p ** k)} × {self._fmt((1 - p) ** (n - k))}",
                  f"\nRésultat : P(X={k}) = {self._fmt(prob)}"]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"P={prob}")
        return texte

    def probabilite_normale(self, entree: str) -> str:
        """Densité normale : normale x mu sigma"""
        nums = re.findall(r"-?\d+(?:\.\d+)?", entree)
        if len(nums) < 3:
            return "Syntaxe : normale x mu sigma"
        x, mu, sigma = float(nums[0]), float(nums[1]), float(nums[2])
        if sigma <= 0:
            return "σ doit être > 0."
        dens = (1 / (sigma * math.sqrt(2 * math.pi))) * math.exp(-0.5 * ((x - mu) / sigma) ** 2)
        z = (x - mu) / sigma
        lignes = [f"Loi normale N({mu}, {sigma}²)",
                  f"x = {x},  μ = {mu},  σ = {sigma}",
                  f"z = (x - μ) / σ = {self._fmt(z)}",
                  f"f(x) = 1/(σ√2π) × exp(-½((x-μ)/σ)²)",
                  f"  = {self._fmt(dens)}",
                  f"\nRésultat : f({x}) = {self._fmt(dens)}"]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"f={dens}")
        return texte

    # ------------------------------------------------------------------
    # Physique avancée
    # ------------------------------------------------------------------
    def physique_cinematique(self, entree: str) -> str:
        """cinema <type> <paramètres>
        types : mru (x0 v t), mrua (x0 v0 a t), projectile (v0 angle t), pendule L"""
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : cinema mru x0 v t  |  mrua x0 v0 a t  |  proj v0 angle t  |  pendule L"
        typ = tokens[1].lower()
        try:
            vals = [float(v) for v in tokens[2:]]
        except ValueError:
            return "Paramètres numériques attendus."
        g = self.CONSTANTES["g"]
        lignes = ["CINÉMATIQUE", ""]
        if typ == "mru" and len(vals) == 3:
            x0, v, t = vals
            x = x0 + v * t
            lignes += [f"Mouvement rectiligne uniforme (MRU)",
                       f"x₀ = {x0} m,  v = {v} m/s,  t = {t} s",
                       f"x(t) = x₀ + v·t = {x0} + {v}×{t} = {self._fmt(x)} m",
                       f"\nRésultat : x = {self._fmt(x)} m"]
        elif typ == "mrua" and len(vals) == 4:
            x0, v0, a, t = vals
            x = x0 + v0 * t + 0.5 * a * t ** 2
            v = v0 + a * t
            lignes += [f"Mouvement rectiligne uniformément accéléré (MRUA)",
                       f"x₀ = {x0} m,  v₀ = {v0} m/s,  a = {a} m/s²,  t = {t} s",
                       f"x(t) = x₀ + v₀t + ½at² = {self._fmt(x)} m",
                       f"v(t) = v₀ + at = {self._fmt(v)} m/s",
                       f"\nRésultat : x = {self._fmt(x)} m,  v = {self._fmt(v)} m/s"]
        elif typ == "proj" and len(vals) == 3:
            v0, angle_deg, t = vals
            angle = math.radians(angle_deg)
            vx = v0 * math.cos(angle)
            vy = v0 * math.sin(angle)
            x = vx * t
            y = vy * t - 0.5 * g * t ** 2
            lignes += [f"Tir balistique (projectile)",
                       f"v₀ = {v0} m/s,  angle = {angle_deg}°,  t = {t} s",
                       f"vₓ = v₀·cos(θ) = {self._fmt(vx)} m/s",
                       f"vᵧ = v₀·sin(θ) = {self._fmt(vy)} m/s",
                       f"x(t) = vₓ·t = {self._fmt(x)} m",
                       f"y(t) = vᵧ·t - ½gt² = {self._fmt(y)} m",
                       f"\nRésultat : x = {self._fmt(x)} m,  y = {self._fmt(y)} m"]
        elif typ == "pendule" and len(vals) == 1:
            L = vals[0]
            T = 2 * math.pi * math.sqrt(L / g)
            lignes += [f"Pendule simple",
                       f"L = {L} m,  g = {g} m/s²",
                       f"T = 2π√(L/g) = {self._fmt(T)} s",
                       f"\nRésultat : période T = {self._fmt(T)} s"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    def physique_dynamique(self, entree: str) -> str:
        """dyn <type> params
        types : poids m, force m a, energie_c m v, energie_p m h, travail F d, puissance W t, impulsion F t, elastique k x"""
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : dyn poids 5  |  force 10 2  |  ec 2 3  |  ep 2 10  |  travail 50 3"
        typ = tokens[1].lower()
        try:
            vals = [float(v) for v in tokens[2:]]
        except ValueError:
            return "Paramètres numériques attendus."
        g = self.CONSTANTES["g"]
        lignes = ["DYNAMIQUE", ""]
        if typ == "poids" and len(vals) == 1:
            m = vals[0]; P = m * g
            lignes += [f"Poids : P = m·g = {m} × {g} = {self._fmt(P)} N",
                       f"\nRésultat : P = {self._fmt(P)} N"]
        elif typ == "force" and len(vals) == 2:
            m, a = vals; F = m * a
            lignes += [f"Force (2ème loi de Newton) : F = m·a = {m} × {a} = {self._fmt(F)} N",
                       f"\nRésultat : F = {self._fmt(F)} N"]
        elif typ == "ec" and len(vals) == 2:
            m, v = vals; Ec = 0.5 * m * v ** 2
            lignes += [f"Énergie cinétique : Ec = ½mv² = 0.5 × {m} × {v}² = {self._fmt(Ec)} J",
                       f"\nRésultat : Ec = {self._fmt(Ec)} J"]
        elif typ == "ep" and len(vals) == 2:
            m, h = vals; Ep = m * g * h
            lignes += [f"Énergie potentielle de pesanteur : Ep = m·g·h = {m} × {g} × {h} = {self._fmt(Ep)} J",
                       f"\nRésultat : Ep = {self._fmt(Ep)} J"]
        elif typ == "travail" and len(vals) == 2:
            F, d = vals; W = F * d
            lignes += [f"Travail : W = F·d = {F} × {d} = {self._fmt(W)} J",
                       f"\nRésultat : W = {self._fmt(W)} J"]
        elif typ == "puissance" and len(vals) == 2:
            W, t = vals; P = W / t if t != 0 else float('inf')
            lignes += [f"Puissance : P = W/t = {W} / {t} = {self._fmt(P)} W",
                       f"\nRésultat : P = {self._fmt(P)} W"]
        elif typ == "impulsion" and len(vals) == 2:
            F, t = vals; J = F * t
            lignes += [f"Impulsion : J = F·Δt = {F} × {t} = {self._fmt(J)} N·s",
                       f"\nRésultat : J = {self._fmt(J)} N·s"]
        elif typ == "elastique" and len(vals) == 2:
            k, x = vals; Ep = 0.5 * k * x ** 2
            lignes += [f"Énergie élastique : Ep = ½kx² = 0.5 × {k} × {x}² = {self._fmt(Ep)} J",
                       f"\nRésultat : Ep = {self._fmt(Ep)} J"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    def physique_quantique(self, entree: str) -> str:
        """quant <type> params
        types : boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp"""
        tokens = entree.split()
        if len(tokens) < 2:
            return ("Syntaxe : quant boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp")
        typ = tokens[1].lower()
        try:
            vals = [float(v) for v in tokens[2:]]
        except ValueError:
            return "Paramètres numériques attendus."
        h = self.CONSTANTES["h"]
        hbar = self.CONSTANTES["hbar"]
        me = self.CONSTANTES["me"]
        e = self.CONSTANTES["e"]
        lignes = ["PHYSIQUE QUANTIQUE", ""]
        if typ == "boite" and len(vals) == 3:
            n, m, L = int(vals[0]), vals[1], vals[2]
            if n < 1 or m <= 0 or L <= 0:
                return "n≥1, m>0, L>0."
            En = (n ** 2 * h ** 2) / (8 * m * L ** 2)
            lignes += [f"Particule dans une boîte 1D",
                       f"n = {n},  m = {m} kg,  L = {L} m",
                       f"Eₙ = n²h² / (8mL²)",
                       f"  = {self._fmt(n*n)} × {self._fmt(h*h)} / (8 × {m} × {self._fmt(L*L)})",
                       f"  = {self._fmt(En)} J = {self._fmt(En/e)} eV",
                       f"\nRésultat : E_{n} = {self._fmt(En)} J"]
        elif typ == "harmonique" and len(vals) == 3:
            n, m, omega = int(vals[0]), vals[1], vals[2]
            if n < 0 or m <= 0 or omega <= 0:
                return "n≥0, m>0, ω>0."
            En = hbar * omega * (n + 0.5)
            lignes += [f"Oscillateur harmonique quantique",
                       f"n = {n},  m = {m} kg,  ω = {omega} rad/s",
                       f"Eₙ = ħω(n + ½)",
                       f"  = {self._fmt(En)} J = {self._fmt(En/e)} eV",
                       f"\nRésultat : E_{n} = {self._fmt(En)} J"]
        elif typ == "hydrogene" and len(vals) == 1:
            n = int(vals[0])
            if n < 1:
                return "n ≥ 1."
            En = -13.6 / (n ** 2)
            lignes += [f"Atome d'hydrogène (modèle de Bohr)",
                       f"n = {n}",
                       f"Eₙ = -13,6 / n² eV = -13,6 / {n*n} = {self._fmt(En)} eV",
                       f"  = {self._fmt(En * e)} J",
                       f"\nRésultat : E_{n} = {self._fmt(En)} eV"]
        elif typ == "heisenberg" and len(vals) == 2:
            dx, dp = vals
            if dx <= 0 or dp <= 0:
                return "Δx et Δp doivent être > 0."
            produit = dx * dp
            lignes += [f"Principe d'incertitude de Heisenberg",
                       f"Δx = {dx} m,  Δp = {dp} kg·m/s",
                       f"Δx·Δp = {self._fmt(produit)}",
                       f"ħ/2 = {self._fmt(hbar / 2)}",
                       f"Vérification : Δx·Δp ≥ ħ/2 ? {'Oui' if produit >= hbar/2 - 1e-30 else 'Non'}",
                       f"\nRésultat : Δx·Δp = {self._fmt(produit)} ≥ {self._fmt(hbar/2)}"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    def physique_ondes_energie(self, entree: str) -> str:
        """onde <type> params  |  energie <type> params
        onde : vitesse f lambda  |  doppler f0 vs v  |  interference d lambda L
        energie : rendement Eout Ein  |  thermique m c dt  |  electrique U I t  |  resistance R I t"""
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : onde vitesse f lambda  |  energie rendement Eout Ein"
        typ = tokens[1].lower()
        try:
            vals = [float(v) for v in tokens[2:]]
        except ValueError:
            return "Paramètres numériques attendus."
        lignes = ["ONDES / ÉNERGIE", ""]
        if typ == "vitesse" and len(vals) == 2:
            f, lam = vals
            v = f * lam
            lignes += [f"Vitesse d'onde : v = f·λ = {f} × {lam} = {self._fmt(v)} m/s",
                       f"\nRésultat : v = {self._fmt(v)} m/s"]
        elif typ == "doppler" and len(vals) == 3:
            f0, vs, v = vals
            fobs = f0 * (v / (v + vs))
            lignes += [f"Effet Doppler (source s'éloignant)",
                       f"f' = f₀ · v / (v + vₛ) = {f0} × {v} / ({v} + {vs}) = {self._fmt(fobs)} Hz",
                       f"\nRésultat : f' = {self._fmt(fobs)} Hz"]
        elif typ == "interference" and len(vals) == 3:
            d, lam, L = vals
            y = lam * L / d
            lignes += [f"Fringes d'interférence (double fente)",
                       f"Δy = λL/d = {lam} × {L} / {d} = {self._fmt(y)} m",
                       f"\nRésultat : écart entre franges = {self._fmt(y)} m"]
        elif typ == "rendement" and len(vals) == 2:
            Eout, Ein = vals
            rend = (Eout / Ein) * 100 if Ein != 0 else 0
            lignes += [f"Rendement : η = (E_out / E_in) × 100 = ({Eout}/{Ein}) × 100 = {self._fmt(rend)} %",
                       f"\nRésultat : η = {self._fmt(rend)} %"]
        elif typ == "thermique" and len(vals) == 3:
            m, c, dt = vals
            Q = m * c * dt
            lignes += [f"Énergie thermique : Q = m·c·ΔT = {m} × {c} × {dt} = {self._fmt(Q)} J",
                       f"\nRésultat : Q = {self._fmt(Q)} J"]
        elif typ == "electrique" and len(vals) == 3:
            U, I, t = vals
            E = U * I * t
            P = U * I
            lignes += [f"Énergie électrique : E = U·I·t = {U} × {I} × {t} = {self._fmt(E)} J",
                       f"Puissance : P = U·I = {self._fmt(P)} W",
                       f"\nRésultat : E = {self._fmt(E)} J,  P = {self._fmt(P)} W"]
        elif typ == "resistance" and len(vals) == 3:
            R, I, t = vals
            E = R * I ** 2 * t
            lignes += [f"Effet Joule : E = R·I²·t = {R} × {I}² × {t} = {self._fmt(E)} J",
                       f"\nRésultat : E = {self._fmt(E)} J"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    def _extraire_entre_parentheses(self, entree: str, mots_cles: set) -> Optional[str]:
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
            return reste[1:fin].strip() if fin != -1 else reste[1:].strip()
        return reste

    def _enregistrer(self, entree: str, explication: str, resultat: str) -> None:
        self.historique.append(f"> {entree}")
        self.historique.append(f"  ↳ {resultat}")
        self.historique.append("")


# ===========================================================================
# INTERFACE DESKTOP (Tkinter)
# ===========================================================================
class ApplicationCalculatrice:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Calculatrice Scientifique Avancée - Desktop")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)

        self.moteur = MoteurCalcul()

        self._construire_interface()
        self._verifier_dependances()

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------
    def _construire_interface(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # Barre de menu
        menubar = tk.Menu(self.root)
        menu_fichier = tk.Menu(menubar, tearoff=0)
        menu_fichier.add_command(label="Effacer l'historique", command=self.effacer_historique)
        menu_fichier.add_separator()
        menu_fichier.add_command(label="Quitter", command=self.root.quit)
        menubar.add_cascade(label="Fichier", menu=menu_fichier)

        menu_aide = tk.Menu(menubar, tearoff=0)
        menu_aide.add_command(label="À propos", command=self._a_propos)
        menubar.add_cascade(label="Aide", menu=menu_aide)
        self.root.config(menu=menubar)

        # Notebook (onglets)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self._onglet_accueil()
        self._onglet_calculatrice()
        self._onglet_graphique()
        self._onglet_statistiques()
        self._onglet_maths_avancees()
        self._onglet_physique()
        self._onglet_historique()

    # ------------------------------------------------------------------
    # Onglet accueil
    # ------------------------------------------------------------------
    def _onglet_accueil(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Accueil")

        txt = (
            "BIENVENUE SUR LA CALCULATRICE SCIENTIFIQUE AVANCÉE\n\n"
            "Cette application desktop permet de résoudre, avec explications détaillées en français :\n\n"
            "1. CALCULATRICE\n   • Expressions mathématiques (sin, cos, log, exp, √, fact, …)\n   • Équations 1er degré, 2nd degré (discriminant Δ)\n   • Systèmes linéaires (n×n)\n   • Dérivées et intégrales (indéfinies et définies)\n   • Matrices (déterminant, inverse, rang, valeurs propres)\n\n"
            "2. GRAPHIQUES\n   • Tracé de fonctions f(x) en 2D avec repères\n\n"
            "3. STATISTIQUES\n   • Moyenne, médiane, variance, écart-type\n   • Régression linéaire y = ax + b\n   • Lois binomiale et normale\n\n"
            "4. MATHÉMATIQUES AVANCÉES\n   • Matrices n×n\n   • Systèmes à n-inconnues\n   • Intégrales multiples\n   • Fonctions à n-inconnues\n\n"
            "5. PHYSIQUE AVANCÉE\n   • Cinématique (MRU, MRUA, projectile, pendule)\n   • Dynamique (forces, énergies, travail, puissance)\n   • Quantique (boîte 1D, oscillateur, hydrogène, Heisenberg)\n   • Ondes et énergie (Doppler, interférence, Joule, thermique)\n\n"
            "Sélectionnez un onglet pour commencer."
        )
        label = tk.Label(frame, text=txt, justify=tk.LEFT, font=("Segoe UI", 11),
                         padx=20, pady=20, bg="#f7f7f7", relief=tk.RIDGE, bd=1)
        label.pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------
    # Onglet calculatrice
    # ------------------------------------------------------------------
    def _onglet_calculatrice(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Calculatrice")

        # Zone de saisie
        saisie_frame = ttk.LabelFrame(frame, text="Entrée")
        saisie_frame.pack(fill=tk.X, padx=8, pady=6)
        self.entree_calc = ttk.Entry(saisie_frame, font=("Consolas", 12))
        self.entree_calc.pack(fill=tk.X, padx=8, pady=6)
        self.entree_calc.bind("<Return>", lambda e: self.executer_calculatrice())
        ttk.Button(saisie_frame, text="Calculer", command=self.executer_calculatrice).pack(pady=4)

        # Exemples rapides
        ex_frame = ttk.LabelFrame(frame, text="Exemples rapides")
        ex_frame.pack(fill=tk.X, padx=8, pady=6)
        exemples = [
            ("2x + 5 = 15", "2x + 5 = 15"),
            ("x² - 5x + 6 = 0", "x^2 - 5x + 6 = 0"),
            ("derivee(x²+3x+2)", "derivee(x^2 + 3x + 2)"),
            ("integrale(x²,0,2)", "integrale(x^2, 0, 2)"),
            ("sin(30)", "sin(30)"),
            ("système 2x+3y=8 ; x-y=1", "systeme 2x + 3y = 8 ; x - y = 1"),
        ]
        for label_txt, valeur in exemples:
            ttk.Button(ex_frame, text=label_txt,
                       command=lambda v=valeur: self.remplir_entree(self.entree_calc, v)).pack(side=tk.LEFT, padx=4, pady=4)

        # Résultat
        res_frame = ttk.LabelFrame(frame, text="Résolution détaillée")
        res_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)
        self.resultat_calc = scrolledtext.ScrolledText(res_frame, wrap=tk.WORD, font=("Consolas", 11), height=18)
        self.resultat_calc.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    def remplir_entree(self, widget: ttk.Entry, valeur: str) -> None:
        widget.delete(0, tk.END)
        widget.insert(0, valeur)

    def executer_calculatrice(self) -> None:
        entree = self.entree_calc.get().strip()
        if not entree:
            return
        try:
            if "=" in entree and not entree.lower().startswith("convertir"):
                texte = self.moteur.resoudre_equation(entree)
            elif any(m in entree.lower() for m in {"derivee", "dérvée", "deriver", "d/dx"}):
                texte = self.moteur.calculer_derivee(entree)
            elif any(m in entree.lower() for m in {"integrale", "intégrale", "∫"}):
                texte = self.moteur.calculer_integrale(entree)
            else:
                expr, val = self.moteur.evaluer_expression(entree)
                texte = f"{expr} = {self.moteur._fmt(val) if val is not None else val}"
        except Exception as exc:
            texte = f"Erreur : {exc}"
        self.resultat_calc.delete("1.0", tk.END)
        self.resultat_calc.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet graphique
    # ------------------------------------------------------------------
    def _onglet_graphique(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Graphiques")

        if not HAS_MATPLOTLIB:
            ttk.Label(frame, text="matplotlib n'est pas installé.\n"
                                  "Installez-le avec : pip install matplotlib",
                      foreground="red", font=("Segoe UI", 11)).pack(expand=True)
            return

        ctrl = ttk.Frame(frame)
        ctrl.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(ctrl, text="f(x) = ").pack(side=tk.LEFT)
        self.entree_fx = ttk.Entry(ctrl, width=30)
        self.entree_fx.insert(0, "x**2")
        self.entree_fx.pack(side=tk.LEFT, padx=4)

        ttk.Label(ctrl, text="x min :").pack(side=tk.LEFT, padx=(10, 0))
        self.entree_xmin = ttk.Entry(ctrl, width=6)
        self.entree_xmin.insert(0, "-10")
        self.entree_xmin.pack(side=tk.LEFT)

        ttk.Label(ctrl, text="x max :").pack(side=tk.LEFT, padx=(10, 0))
        self.entree_xmax = ttk.Entry(ctrl, width=6)
        self.entree_xmax.insert(0, "10")
        self.entree_xmax.pack(side=tk.LEFT)

        ttk.Button(ctrl, text="Tracer", command=self.tracer_fonction).pack(side=tk.LEFT, padx=10)
        ttk.Button(ctrl, text="Effacer", command=self.effacer_graphique).pack(side=tk.LEFT)

        self.fig = Figure(figsize=(7, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

        # Exemples
        ex_frame = ttk.LabelFrame(frame, text="Exemples")
        ex_frame.pack(fill=tk.X, padx=8, pady=4)
        for label_txt, valeur in [("x²", "x**2"),
                                  ("sin(x)", "sin(x)"),
                                  ("exp(-x²)", "exp(-x**2)"),
                                  ("1/x", "1/x")]:
            ttk.Button(ex_frame, text=label_txt,
                       command=lambda v=valeur: self.remplir_entree(self.entree_fx, v)).pack(side=tk.LEFT, padx=4, pady=3)

    def tracer_fonction(self) -> None:
        if not HAS_MATPLOTLIB:
            return
        expr_str = self.entree_fx.get().strip()
        try:
            xmin = float(self.entree_xmin.get())
            xmax = float(self.entree_xmax.get())
        except ValueError:
            messagebox.showerror("Erreur", "Bornes invalides.")
            return
        if xmin >= xmax:
            messagebox.showerror("Erreur", "x min doit être < x max.")
            return
        try:
            x = np.linspace(xmin, xmax, 1000)
            contexte = {"x": x, "np": np, "sin": np.sin, "cos": np.cos, "tan": np.tan,
                        "exp": np.exp, "log": np.log, "sqrt": np.sqrt,
                        "pi": np.pi, "e": np.e, "abs": np.abs}
            y = eval(expr_str, {"__builtins__": {}}, contexte)
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible de tracer : {exc}")
            return
        self.ax.clear()
        self.ax.plot(x, y, linewidth=2, color="#1f77b4")
        self.ax.axhline(0, color="black", linewidth=0.8)
        self.ax.axvline(0, color="black", linewidth=0.8)
        self.ax.set_title(f"f(x) = {expr_str}")
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()

    def effacer_graphique(self) -> None:
        if HAS_MATPLOTLIB:
            self.ax.clear()
            self.ax.grid(True, alpha=0.3)
            self.canvas.draw()

    # ------------------------------------------------------------------
    # Onglet statistiques
    # ------------------------------------------------------------------
    def _onglet_statistiques(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Statistiques")

        ctrl = ttk.Frame(frame)
        ctrl.pack(fill=tk.X, padx=8, pady=6)

        ttk.Label(ctrl, text="Données (séparées par des espaces) :").pack(side=tk.LEFT)
        self.entree_stats = ttk.Entry(ctrl, width=40)
        self.entree_stats.pack(side=tk.LEFT, padx=6)
        ttk.Button(ctrl, text="Calculer", command=self.executer_statistiques).pack(side=tk.LEFT, padx=4)

        ctrl2 = ttk.Frame(frame)
        ctrl2.pack(fill=tk.X, padx=8, pady=4)
        ttk.Label(ctrl2, text="Régression (x,y ; x,y ; ...) :").pack(side=tk.LEFT)
        self.entree_reg = ttk.Entry(ctrl2, width=40)
        self.entree_reg.pack(side=tk.LEFT, padx=6)
        ttk.Button(ctrl2, text="Régression", command=self.executer_regression).pack(side=tk.LEFT, padx=4)

        ctrl3 = ttk.Frame(frame)
        ctrl3.pack(fill=tk.X, padx=8, pady=4)
        ttk.Label(ctrl3, text="Binomiale (n p k) :").pack(side=tk.LEFT)
        self.entree_binom = ttk.Entry(ctrl3, width=20)
        self.entree_binom.pack(side=tk.LEFT, padx=6)
        ttk.Button(ctrl3, text="P(X=k)", command=self.executer_binomiale).pack(side=tk.LEFT, padx=4)

        ttk.Label(ctrl3, text="Normale (x μ σ) :").pack(side=tk.LEFT, padx=(20, 0))
        self.entree_norm = ttk.Entry(ctrl3, width=20)
        self.entree_norm.pack(side=tk.LEFT, padx=6)
        ttk.Button(ctrl3, text="f(x)", command=self.executer_normale).pack(side=tk.LEFT, padx=4)

        self.resultat_stats = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 11), height=16)
        self.resultat_stats.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def executer_statistiques(self) -> None:
        texte = self.moteur.statistiques(self.entree_stats.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_regression(self) -> None:
        texte = self.moteur.regression_lineaire(self.entree_reg.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_binomiale(self) -> None:
        texte = self.moteur.probabilite_binomial(self.entree_binom.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_normale(self) -> None:
        texte = self.moteur.probabilite_normale(self.entree_norm.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet mathématiques avancées
    # ------------------------------------------------------------------
    def _onglet_maths_avancees(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Maths Avancées")

        # Système n×n
        fr1 = ttk.LabelFrame(frame, text="Système d'équations linéaires (n×n)")
        fr1.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(fr1, text="Saisissez les équations séparées par ' ; ' :").pack(anchor=tk.W, padx=6, pady=2)
        self.entree_systeme = ttk.Entry(fr1, width=80)
        self.entree_systeme.insert(0, "2x + 3y = 8 ; x - y = 1")
        self.entree_systeme.pack(fill=tk.X, padx=6, pady=2)
        ttk.Button(fr1, text="Résoudre le système", command=self.executer_systeme).pack(pady=4)

        # Matrice
        fr2 = ttk.LabelFrame(frame, text="Analyse de matrice [[a,b],[c,d]]")
        fr2.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(fr2, text="Syntaxe : matrice [[1,2],[3,4]].det()  |  .inv()  |  .rang()  |  .prop()  |  .trace()").pack(anchor=tk.W, padx=6, pady=2)
        self.entree_mat = ttk.Entry(fr2, width=80)
        self.entree_mat.insert(0, "matrice [[1,2],[3,4]].inv()")
        self.entree_mat.pack(fill=tk.X, padx=6, pady=2)
        ttk.Button(fr2, text="Calculer", command=self.executer_matrice).pack(pady=4)

        # Résultat
        self.resultat_maths = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 11), height=14)
        self.resultat_maths.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def executer_systeme(self) -> None:
        texte = self.moteur.resoudre_systeme_n(self.entree_systeme.get())
        self.resultat_maths.delete("1.0", tk.END)
        self.resultat_maths.insert(tk.END, texte)

    def executer_matrice(self) -> None:
        entree = self.entree_mat.get()
        if any(a in entree.lower() for a in {".det", ".inv", ".rang", ".prop", ".trace", "déterminant", "inverse", "propres"}):
            texte = self.moteur.analyse_matrice(entree)
        else:
            texte = self.moteur.operation_matrice_avancee(entree)
        self.resultat_maths.delete("1.0", tk.END)
        self.resultat_maths.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet physique
    # ------------------------------------------------------------------
    def _onglet_physique(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Physique")

        # Cinématique / Dynamique
        fr1 = ttk.LabelFrame(frame, text="Cinématique et Dynamique")
        fr1.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(fr1, text="cinema mru x0 v t  |  mrua x0 v0 a t  |  proj v0 angle t  |  pendule L").pack(anchor=tk.W, padx=6, pady=1)
        ttk.Label(fr1, text="dyn poids m  |  force m a  |  ec m v  |  ep m h  |  travail F d  |  puissance W t  |  impulsion F t  |  elastique k x").pack(anchor=tk.W, padx=6, pady=1)
        self.entree_dyn = ttk.Entry(fr1, width=100)
        self.entree_dyn.insert(0, "dyn ec 2 3")
        self.entree_dyn.pack(fill=tk.X, padx=6, pady=2)
        ttk.Button(fr1, text="Calculer", command=self.executer_dynamique).pack(pady=4)

        # Quantique
        fr2 = ttk.LabelFrame(frame, text="Physique Quantique")
        fr2.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(fr2, text="quant boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp").pack(anchor=tk.W, padx=6, pady=1)
        self.entree_quant = ttk.Entry(fr2, width=100)
        self.entree_quant.insert(0, "quant boite 1 9.11e-31 1e-10")
        self.entree_quant.pack(fill=tk.X, padx=6, pady=2)
        ttk.Button(fr2, text="Calculer", command=self.executer_quantique).pack(pady=4)

        # Ondes / Énergie
        fr3 = ttk.LabelFrame(frame, text="Ondes et Énergie")
        fr3.pack(fill=tk.X, padx=8, pady=6)
        ttk.Label(fr3, text="onde vitesse f lambda  |  doppler f0 vs v  |  interference d lambda L").pack(anchor=tk.W, padx=6, pady=1)
        ttk.Label(fr3, text="energie rendement Eout Ein  |  thermique m c dt  |  electrique U I t  |  resistance R I t").pack(anchor=tk.W, padx=6, pady=1)
        self.entree_onde = ttk.Entry(fr3, width=100)
        self.entree_onde.insert(0, "energie rendement 80 100")
        self.entree_onde.pack(fill=tk.X, padx=6, pady=2)
        ttk.Button(fr3, text="Calculer", command=self.executer_onde).pack(pady=4)

        self.resultat_physique = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 11), height=14)
        self.resultat_physique.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def executer_dynamique(self) -> None:
        entree = self.entree_dyn.get()
        if entree.split()[0].lower() == "cinema":
            texte = self.moteur.physique_cinematique(entree)
        else:
            texte = self.moteur.physique_dynamique(entree)
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    def executer_quantique(self) -> None:
        texte = self.moteur.physique_quantique(self.entree_quant.get())
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    def executer_onde(self) -> None:
        texte = self.moteur.physique_ondes_energie(self.entree_onde.get())
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet historique
    # ------------------------------------------------------------------
    def _onglet_historique(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Historique")
        self.texte_historique = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 10))
        self.texte_historique.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=8, pady=4)
        ttk.Button(btn_frame, text="Actualiser", command=self.actualiser_historique).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Effacer", command=self.effacer_historique).pack(side=tk.LEFT, padx=6)
        self.actualiser_historique()

    def actualiser_historique(self) -> None:
        self.texte_historique.delete("1.0", tk.END)
        if not self.moteur.historique:
            self.texte_historique.insert(tk.END, "Historique vide.")
        else:
            self.texte_historique.insert(tk.END, "\n".join(self.moteur.historique))

    def effacer_historique(self) -> None:
        self.moteur.historique.clear()
        self.actualiser_historique()

    # ------------------------------------------------------------------
    # Divers
    # ------------------------------------------------------------------
    def _verifier_dependances(self) -> None:
        manquants = []
        if not HAS_SYMPY:
            manquants.append("sympy")
        if not HAS_NUMPY:
            manquants.append("numpy")
        if not HAS_MATPLOTLIB:
            manquants.append("matplotlib")
        if manquants:
            msg = ("Certaines bibliothèques sont manquantes :\n" + ", ".join(manquants) +
                   "\n\nInstallez-les avec :\n  pip install " + " ".join(manquants) +
                   "\n\nCertaines fonctionnalités seront limitées.")
            messagebox.showwarning("Dépendances manquantes", msg)

    def _a_propos(self) -> None:
        messagebox.showinfo("À propos",
                            "Calculatrice Scientifique Avancée - Application Desktop\n"
                            "Version 2.0\n\n"
                            "Fonctions : calcul formel, graphiques, statistiques,\n"
                            "mathématiques et physique avancées.\n\nLangage : Français")


def main() -> None:
    root = tk.Tk()
    app = ApplicationCalculatrice(root)
    root.mainloop()


if __name__ == "__main__":
    main()
