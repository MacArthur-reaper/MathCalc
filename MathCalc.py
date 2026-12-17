#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MathCalc - Calculatrice Scientifique Avancée
============================================
Application desktop moderne, complète et facile d'utilisation.
Résout mathématiques, statistiques, physique avancée avec explications détaillées.

Auteur : MathCalc
Version : 2.0
"""

from __future__ import annotations

import math
import cmath
import re
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from typing import Optional, List, Tuple, Dict, Any, Union

# ---------------------------------------------------------------------------
# Dépendances optionnelles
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
# PALETTE & STYLE MODERNE
# ===========================================================================
COLORS = {
    "bg": "#f0f4f8",
    "surface": "#ffffff",
    "primary": "#4f46e5",      # indigo
    "primary_hover": "#4338ca",
    "secondary": "#06b6d4",    # cyan
    "accent": "#10b981",       # emerald
    "danger": "#ef4444",       # red
    "warning": "#f59e0b",      # amber
    "text": "#1f2937",
    "text_secondary": "#6b7280",
    "border": "#e5e7eb",
    "success": "#22c55e",
    "card": "#ffffff",
}

TAB_COLORS = [
    "#4f46e5", "#06b6d4", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899",
]


class ModernButton(tk.Canvas):
    """Bouton moderne avec effet de survol et couleurs personnalisées."""

    def __init__(
        self,
        parent,
        text: str,
        command=None,
        bg: str = COLORS["primary"],
        fg: str = "#ffffff",
        width: int = 150,
        height: int = 40,
        radius: int = 12,
        font: tuple = ("Segoe UI", 10, "bold"),
        icon: str = "",
    ):
        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bd=0,
            bg=parent["bg"] if hasattr(parent, "bg") else COLORS["bg"],
        )
        self.command = command
        self.text = text
        self.bg = bg
        self.fg = fg
        self.width = width
        self.height = height
        self.radius = radius
        self.font = font
        self.icon = icon
        self._hovered = False

        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _draw(self):
        self.delete("all")
        c = self.bg if not self._hovered else self._lighten(self.bg, 0.1)
        x0, y0, x1, y1 = 2, 2, self.width - 2, self.height - 2
        r = self.radius
        self.create_round_rect(x0, y0, x1, y1, r, fill=c, outline="")
        label = f"{self.icon}  {self.text}" if self.icon else self.text
        self.create_text(
            self.width // 2,
            self.height // 2,
            text=label,
            fill=self.fg,
            font=self.font,
        )

    @staticmethod
    def _lighten(hex_color: str, factor: float) -> str:
        hex_color = hex_color.lstrip("#")
        rgb = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
        rgb = tuple(min(255, int(c + (255 - c) * factor)) for c in rgb)
        return "#{:02x}{:02x}{:02x}".format(*rgb)

    def _on_enter(self, _):
        self._hovered = True
        self._draw()

    def _on_leave(self, _):
        self._hovered = False
        self._draw()

    def _on_click(self, _):
        self._draw_pressed()

    def _on_release(self, _):
        self._draw()
        if self.command:
            self.command()

    def _draw_pressed(self):
        self.delete("all")
        c = self._darken(self.bg, 0.15)
        x0, y0, x1, y1 = 2, 2, self.width - 2, self.height - 2
        r = self.radius
        self.create_round_rect(x0, y0, x1, y1, r, fill=c, outline="")
        label = f"{self.icon}  {self.text}" if self.text else ""
        self.create_text(
            self.width // 2,
            self.height // 2,
            text=label,
            fill=self.fg,
            font=self.font,
        )

    @staticmethod
    def _darken(hex_color: str, factor: float) -> str:
        hex_color = hex_color.lstrip("#")
        rgb = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
        rgb = tuple(max(0, int(c * (1 - factor))) for c in rgb)
        return "#{:02x}{:02x}{:02x}".format(*rgb)

    def create_round_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)


# ===========================================================================
# MOTEUR DE CALCUL
# ===========================================================================
class MoteurCalcul:
    """Moteur de calcul scientifique et physique."""

    CONSTANTES: Dict[str, float] = {
        "c": 299_792_458.0,
        "g": 9.80665,
        "G": 6.67430e-11,
        "h": 6.62607015e-34,
        "hbar": 1.054571817e-34,
        "k": 1.380649e-23,
        "e": 1.602176634e-19,
        "me": 9.1093837015e-31,
        "mp": 1.67262192369e-27,
        "Na": 6.02214076e23,
        "R": 8.314462618,
        "epsilon0": 8.8541878128e-12,
        "mu0": 1.25663706212e-6,
        "atm": 101325.0,
        "sigma": 5.670374419e-8,
        "pi": math.pi,
        "euler": math.e,
    }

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
    # Outils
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
    # Équations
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
        lignes = [f"Résolution de : {entree}",
                  f"Inconnue(s) : {', '.join(str(s) for s in symboles)}", ""]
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
                        lignes.append("Type : second degré (résolution formelle)")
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
            eqs.append(sp.Eq(sp.sympify(self._normaliser(g.strip())),
                             sp.sympify(self._normaliser(d.strip()))))
            eg = sp.sympify(self._normaliser(g.strip()))
            ed = sp.sympify(self._normaliser(d.strip()))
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
    # Matrices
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
        if not HAS_SYMPY:
            return "sympy requis."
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
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : dyn poids m  |  force m a  |  ec m v  |  ep m h  |  travail F d  |  puissance W t  |  impulsion F t  |  elastique k x"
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
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : onde vitesse f lambda  |  doppler f0 vs v  |  energie rendement Eout Ein"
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
# APPLICATION DESKTOP MODERNE
# ===========================================================================
class MathCalcApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MathCalc - Calculatrice Scientifique Avancée")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg=COLORS["bg"])

        self.moteur = MoteurCalcul()
        self._setup_styles()
        self._construire_interface()
        self._verifier_dependances()

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TNotebook", background=COLORS["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=COLORS["surface"],
                        foreground=COLORS["text_secondary"],
                        padding=[20, 10],
                        font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", COLORS["primary"])],
                  foreground=[("selected", "#ffffff")])

    # ------------------------------------------------------------------
    # Construction interface
    # ------------------------------------------------------------------
    def _construire_interface(self):
        # Barre de titre personnalisée
        header = tk.Frame(self.root, bg=COLORS["primary"], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        lbl_title = tk.Label(header, text="🧮 MathCalc",
                             font=("Segoe UI", 20, "bold"),
                             bg=COLORS["primary"], fg="#ffffff")
        lbl_title.pack(side=tk.LEFT, padx=20, pady=15)

        lbl_sub = tk.Label(header, text="Calculatrice Scientifique Avancée",
                           font=("Segoe UI", 11),
                           bg=COLORS["primary"], fg="#c7c7ff")
        lbl_sub.pack(side=tk.LEFT, padx=(0, 20), pady=15)

        # Notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self._onglet_accueil()
        self._onglet_calculatrice()
        self._onglet_graphique()
        self._onglet_statistiques()
        self._onglet_maths_avancees()
        self._onglet_physique()
        self._onglet_historique()

        # Barre de statut
        self.status = tk.Label(self.root, text="Prêt",
                               bg=COLORS["surface"], fg=COLORS["text_secondary"],
                               anchor=tk.W, font=("Segoe UI", 9), padx=10, pady=4)
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

    # ------------------------------------------------------------------
    # Onglet Accueil
    # ------------------------------------------------------------------
    def _onglet_accueil(self):
        frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(frame, text="🏠  Accueil")

        # Carte de bienvenue
        card = tk.Frame(frame, bg=COLORS["card"], bd=0, relief=tk.FLAT)
        card.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)

        txt = ("Bienvenue sur MathCalc !\n\n"
               "Une calculatrice scientifique moderne et complète qui résout "
               "vos problèmes et vous explique chaque étape en français.\n\n")
        lbl = tk.Label(card, text=txt, font=("Segoe UI", 13, "bold"),
                       bg=COLORS["card"], fg=COLORS["text"], justify=tk.LEFT)
        lbl.pack(anchor=tk.W, padx=25, pady=(25, 10))

        features = [
            ("🧮 Calculatrice", "Équations 1er/2nd degré, dérivées, intégrales"),
            ("📈 Graphiques", "Tracé de fonctions f(x) en 2D"),
            ("📊 Statistiques", "Moyenne, variance, régression, lois de probabilité"),
            ("🔢 Maths Avancées", "Matrices n×n, systèmes à n-inconnues"),
            ("⚛️ Physique", "Cinématique, dynamique, quantique, ondes, énergie"),
        ]
        for title, desc in features:
            row = tk.Frame(card, bg=COLORS["card"])
            row.pack(fill=tk.X, padx=25, pady=6)
            tk.Label(row, text=title, font=("Segoe UI", 11, "bold"),
                     bg=COLORS["card"], fg=COLORS["primary"], width=22, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(row, text=desc, font=("Segoe UI", 10),
                     bg=COLORS["card"], fg=COLORS["text_secondary"], anchor=tk.W).pack(side=tk.LEFT)

    # ------------------------------------------------------------------
    # Helper pour onglets
    # ------------------------------------------------------------------
    def _creer_onglet(self, nom: str, icon: str = "") -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(frame, text=f"{icon}  {nom}")
        return frame

    def _ajouter_saisie(self, parent, label: str, placeholder: str = "") -> ttk.Entry:
        lab = tk.Label(parent, text=label, font=("Segoe UI", 10, "bold"),
                       bg=COLORS["bg"], fg=COLORS["text"])
        lab.pack(anchor=tk.W, padx=10, pady=(8, 2))
        ent = ttk.Entry(parent, font=("Consolas", 11), width=80)
        ent.pack(fill=tk.X, padx=10, pady=(0, 8))
        if placeholder:
            ent.insert(0, placeholder)
        return ent

    def _ajouter_resultat(self, parent) -> scrolledtext.ScrolledText:
        lab = tk.Label(parent, text="Résultat détaillé",
                       font=("Segoe UI", 10, "bold"),
                       bg=COLORS["bg"], fg=COLORS["text"])
        lab.pack(anchor=tk.W, padx=10, pady=(8, 2))
        txt = scrolledtext.ScrolledText(parent, wrap=tk.WORD, font=("Consolas", 11),
                                        height=14, bg=COLORS["surface"],
                                        relief=tk.FLAT, bd=1, highlightbackground=COLORS["border"],
                                        highlightthickness=1)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        return txt

    def _ajouter_bouton(self, parent, text: str, command, icon: str = "",
                        bg: str = COLORS["primary"], width: int = 160) -> ModernButton:
        btn = ModernButton(parent, text=text, command=command,
                           bg=bg, width=width, icon=icon)
        btn.pack(pady=8)
        return btn

    # ------------------------------------------------------------------
    # Onglet Calculatrice
    # ------------------------------------------------------------------
    def _onglet_calculatrice(self):
        frame = self._creer_onglet("Calculatrice", "🧮")

        ent = self._ajouter_saisie(frame, "Entrez votre calcul ou équation :",
                                   "Ex: 2x + 5 = 15  ou  x^2 - 5x + 6 = 0")
        self.entree_calc = ent
        ent.bind("<Return>", lambda e: self.executer_calculatrice())

        btn_frame = tk.Frame(frame, bg=COLORS["bg"])
        btn_frame.pack(fill=tk.X, padx=10, pady=6)
        self._ajouter_bouton(btn_frame, "Calculer", self.executer_calculatrice, "▶", width=140)
        self._ajouter_bouton(btn_frame, "Effacer", lambda: ent.delete(0, tk.END),
                             "🗑", bg=COLORS["danger"], width=140)

        # Exemples rapides
        ex_frame = tk.LabelFrame(frame, text="Exemples rapides", bg=COLORS["bg"],
                                 fg=COLORS["text"], font=("Segoe UI", 10, "bold"))
        ex_frame.pack(fill=tk.X, padx=10, pady=8)
        exemples = [
            ("2x + 5 = 15", "2x + 5 = 15"),
            ("x² - 5x + 6 = 0", "x^2 - 5x + 6 = 0"),
            ("dérivée", "derivee(x^2 + 3x + 2)"),
            ("intégrale", "integrale(x^2, 0, 2)"),
            ("sin(30)", "sin(30)"),
            ("système", "systeme 2x + 3y = 8 ; x - y = 1"),
        ]
        for label_txt, valeur in exemples:
            b = tk.Button(ex_frame, text=f"{label_txt}\n{valeur}",
                          command=lambda v=valeur: self.remplir_entree(ent, v),
                          bg=COLORS["surface"], fg=COLORS["text"],
                          font=("Segoe UI", 9), relief=tk.FLAT, bd=1,
                          highlightbackground=COLORS["border"], highlightthickness=1,
                          cursor="hand2", width=18, height=3, justify=tk.LEFT)
            b.pack(side=tk.LEFT, padx=4, pady=4)

        self.resultat_calc = self._ajouter_resultat(frame)

    def remplir_entree(self, widget: ttk.Entry, valeur: str):
        widget.delete(0, tk.END)
        widget.insert(0, valeur)

    def executer_calculatrice(self):
        entree = self.entree_calc.get().strip()
        if not entree:
            return
        try:
            if "=" in entree and not entree.lower().startswith("convertir"):
                texte = self.moteur.resoudre_equation(entree)
            elif any(m in entree.lower() for m in {"derivee", "dérivée", "deriver", "d/dx"}):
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
        self.status.config(text="Calcul terminé")

    # ------------------------------------------------------------------
    # Onglet Graphique
    # ------------------------------------------------------------------
    def _onglet_graphique(self):
        frame = self._creer_onglet("Graphiques", "📈")

        if not HAS_MATPLOTLIB:
            tk.Label(frame, text="matplotlib n'est pas installé.\n"
                                 "Installez avec : pip install matplotlib",
                     fg=COLORS["danger"], bg=COLORS["bg"],
                     font=("Segoe UI", 12)).pack(expand=True)
            return

        ctrl = tk.Frame(frame, bg=COLORS["bg"])
        ctrl.pack(fill=tk.X, padx=10, pady=8)

        tk.Label(ctrl, text="f(x) = ", bg=COLORS["bg"], fg=COLORS["text"],
                 font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.entree_fx = ttk.Entry(ctrl, width=30, font=("Consolas", 11))
        self.entree_fx.insert(0, "x**2")
        self.entree_fx.pack(side=tk.LEFT, padx=6)

        tk.Label(ctrl, text="x min :", bg=COLORS["bg"], fg=COLORS["text"]).pack(side=tk.LEFT, padx=(12, 0))
        self.entree_xmin = ttk.Entry(ctrl, width=6, font=("Consolas", 11))
        self.entree_xmin.insert(0, "-10")
        self.entree_xmin.pack(side=tk.LEFT)

        tk.Label(ctrl, text="x max :", bg=COLORS["bg"], fg=COLORS["text"]).pack(side=tk.LEFT, padx=(12, 0))
        self.entree_xmax = ttk.Entry(ctrl, width=6, font=("Consolas", 11))
        self.entree_xmax.insert(0, "10")
        self.entree_xmax.pack(side=tk.LEFT)

        self._ajouter_bouton(ctrl, "Tracer", self.tracer_fonction, "📊", width=120)
        self._ajouter_bouton(ctrl, "Effacer", self.effacer_graphique, "🗑",
                             bg=COLORS["danger"], width=120)

        self.fig = Figure(figsize=(8, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        ex_frame = tk.LabelFrame(frame, text="Exemples", bg=COLORS["bg"],
                                 fg=COLORS["text"], font=("Segoe UI", 10, "bold"))
        ex_frame.pack(fill=tk.X, padx=10, pady=4)
        for label_txt, valeur in [("x²", "x**2"), ("sin(x)", "sin(x)"),
                                  ("exp(-x²)", "exp(-x**2)"), ("1/x", "1/x")]:
            b = tk.Button(ex_frame, text=label_txt,
                          command=lambda v=valeur: self.remplir_entree(self.entree_fx, v),
                          bg=COLORS["surface"], fg=COLORS["text"],
                          font=("Segoe UI", 10), relief=tk.FLAT, bd=1,
                          highlightbackground=COLORS["border"], highlightthickness=1,
                          cursor="hand2", width=12)
            b.pack(side=tk.LEFT, padx=4, pady=4)

    def tracer_fonction(self):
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
        self.ax.plot(x, y, linewidth=2.5, color=COLORS["primary"])
        self.ax.axhline(0, color="black", linewidth=0.8)
        self.ax.axvline(0, color="black", linewidth=0.8)
        self.ax.set_title(f"f(x) = {expr_str}", fontsize=12, fontweight="bold")
        self.ax.set_xlabel("x", fontsize=10)
        self.ax.set_ylabel("f(x)", fontsize=10)
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()
        self.status.config(text="Graphique tracé")

    def effacer_graphique(self):
        if HAS_MATPLOTLIB:
            self.ax.clear()
            self.ax.grid(True, alpha=0.3)
            self.canvas.draw()

    # ------------------------------------------------------------------
    # Onglet Statistiques
    # ------------------------------------------------------------------
    def _onglet_statistiques(self):
        frame = self._creer_onglet("Statistiques", "📊")

        self.entree_stats = self._ajouter_saisie(frame, "Données (séparées par des espaces) :",
                                                 "Ex: 1 2 3 4 5 6 7 8 9 10")
        self._ajouter_bouton(frame, "Calculer les stats", self.executer_statistiques, "📈")

        self.entree_reg = self._ajouter_saisie(frame, "Régression linéaire (x,y ; x,y ; ...) :",
                                               "Ex: 1,2 ; 2,4 ; 3,6 ; 4,8")
        self._ajouter_bouton(frame, "Régression", self.executer_regression, "📉")

        fr = tk.Frame(frame, bg=COLORS["bg"])
        fr.pack(fill=tk.X, padx=10, pady=6)
        self.entree_binom = self._ajouter_saisie(fr, "Loi binomiale (n p k) :",
                                                 "Ex: 10 0.5 3")
        self.entree_binom.pack(fill=tk.X, padx=10, pady=(0, 8))
        self._ajouter_bouton(fr, "P(X=k)", self.executer_binomiale, "🎲")

        self.entree_norm = self._ajouter_saisie(fr, "Loi normale (x μ σ) :",
                                                "Ex: 1.5 0 1")
        self.entree_norm.pack(fill=tk.X, padx=10, pady=(0, 8))
        self._ajouter_bouton(fr, "f(x)", self.executer_normale, "🔔")

        self.resultat_stats = self._ajouter_resultat(frame)

    def executer_statistiques(self):
        texte = self.moteur.statistiques(self.entree_stats.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_regression(self):
        texte = self.moteur.regression_lineaire(self.entree_reg.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_binomiale(self):
        texte = self.moteur.probabilite_binomial(self.entree_binom.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    def executer_normale(self):
        texte = self.moteur.probabilite_normale(self.entree_norm.get())
        self.resultat_stats.delete("1.0", tk.END)
        self.resultat_stats.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet Maths Avancées
    # ------------------------------------------------------------------
    def _onglet_maths_avancees(self):
        frame = self._creer_onglet("Maths Avancées", "🔢")

        fr1 = tk.LabelFrame(frame, text="Système d'équations linéaires (n×n)",
                            bg=COLORS["bg"], fg=COLORS["text"],
                            font=("Segoe UI", 10, "bold"))
        fr1.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(fr1, text="Saisissez les équations séparées par ' ; ' :",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"]).pack(anchor=tk.W, padx=8, pady=2)
        self.entree_systeme = ttk.Entry(fr1, width=100, font=("Consolas", 11))
        self.entree_systeme.insert(0, "2x + 3y = 8 ; x - y = 1")
        self.entree_systeme.pack(fill=tk.X, padx=8, pady=4)
        self._ajouter_bouton(fr1, "Résoudre le système", self.executer_systeme, "🔢", width=180)

        fr2 = tk.LabelFrame(frame, text="Analyse de matrice [[a,b],[c,d]]",
                            bg=COLORS["bg"], fg=COLORS["text"],
                            font=("Segoe UI", 10, "bold"))
        fr2.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(fr2, text="Ex: matrice [[1,2],[3,4]].inv()  |  .det()  |  .rang()  |  .prop()  |  .trace()",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"]).pack(anchor=tk.W, padx=8, pady=2)
        self.entree_mat = ttk.Entry(fr2, width=100, font=("Consolas", 11))
        self.entree_mat.insert(0, "matrice [[1,2],[3,4]].inv()")
        self.entree_mat.pack(fill=tk.X, padx=8, pady=4)
        self._ajouter_bouton(fr2, "Calculer", self.executer_matrice, "🔷", width=180)

        self.resultat_maths = self._ajouter_resultat(frame)

    def executer_systeme(self):
        texte = self.moteur.resoudre_systeme_n(self.entree_systeme.get())
        self.resultat_maths.delete("1.0", tk.END)
        self.resultat_maths.insert(tk.END, texte)

    def executer_matrice(self):
        entree = self.entree_mat.get()
        if any(a in entree.lower() for a in {".det", ".inv", ".rang", ".prop", ".trace",
                                             "déterminant", "inverse", "propres"}):
            texte = self.moteur.analyse_matrice(entree)
        else:
            texte = self.moteur.operation_matrice_avancee(entree)
        self.resultat_maths.delete("1.0", tk.END)
        self.resultat_maths.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet Physique
    # ------------------------------------------------------------------
    def _onglet_physique(self):
        frame = self._creer_onglet("Physique", "⚛️")

        fr1 = tk.LabelFrame(frame, text="Cinématique et Dynamique",
                            bg=COLORS["bg"], fg=COLORS["text"],
                            font=("Segoe UI", 10, "bold"))
        fr1.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr1, text="cinema mru x0 v t  |  mrua x0 v0 a t  |  proj v0 angle t  |  pendule L",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        tk.Label(fr1, text="dyn poids m  |  force m a  |  ec m v  |  ep m h  |  travail F d  |  puissance W t  |  impulsion F t  |  elastique k x",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_dyn = ttk.Entry(fr1, width=110, font=("Consolas", 11))
        self.entree_dyn.insert(0, "dyn ec 2 3")
        self.entree_dyn.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr1, "Calculer", self.executer_dynamique, "⚡", width=180)

        fr2 = tk.LabelFrame(frame, text="Physique Quantique",
                            bg=COLORS["bg"], fg=COLORS["text"],
                            font=("Segoe UI", 10, "bold"))
        fr2.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr2, text="quant boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_quant = ttk.Entry(fr2, width=110, font=("Consolas", 11))
        self.entree_quant.insert(0, "quant boite 1 9.11e-31 1e-10")
        self.entree_quant.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr2, "Calculer", self.executer_quantique, "⚛️", width=180)

        fr3 = tk.LabelFrame(frame, text="Ondes et Énergie",
                            bg=COLORS["bg"], fg=COLORS["text"],
                            font=("Segoe UI", 10, "bold"))
        fr3.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr3, text="onde vitesse f lambda  |  doppler f0 vs v  |  interference d lambda L",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        tk.Label(fr3, text="energie rendement Eout Ein  |  thermique m c dt  |  electrique U I t  |  resistance R I t",
                 bg=COLORS["bg"], fg=COLORS["text_secondary"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_onde = ttk.Entry(fr3, width=110, font=("Consolas", 11))
        self.entree_onde.insert(0, "energie rendement 80 100")
        self.entree_onde.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr3, "Calculer", self.executer_onde, "⚡", width=180)

        self.resultat_physique = self._ajouter_resultat(frame)

    def executer_dynamique(self):
        entree = self.entree_dyn.get()
        if entree.split()[0].lower() == "cinema":
            texte = self.moteur.physique_cinematique(entree)
        else:
            texte = self.moteur.physique_dynamique(entree)
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    def executer_quantique(self):
        texte = self.moteur.physique_quantique(self.entree_quant.get())
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    def executer_onde(self):
        texte = self.moteur.physique_ondes_energie(self.entree_onde.get())
        self.resultat_physique.delete("1.0", tk.END)
        self.resultat_physique.insert(tk.END, texte)

    # ------------------------------------------------------------------
    # Onglet Historique
    # ------------------------------------------------------------------
    def _onglet_historique(self):
        frame = self._creer_onglet("Historique", "🕒")
        self.texte_historique = scrolledtext.ScrolledText(frame, wrap=tk.WORD,
                                                          font=("Consolas", 10),
                                                          bg=COLORS["surface"],
                                                          relief=tk.FLAT, bd=1,
                                                          highlightbackground=COLORS["border"],
                                                          highlightthickness=1)
        self.texte_historique.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        btn_frame = tk.Frame(frame, bg=COLORS["bg"])
        btn_frame.pack(fill=tk.X, padx=10, pady=4)
        self._ajouter_bouton(btn_frame, "Actualiser", self.actualiser_historique, "🔄", width=140)
        self._ajouter_bouton(btn_frame, "Effacer", self.effacer_historique, "🗑",
                             bg=COLORS["danger"], width=140)
        self.actualiser_historique()

    def actualiser_historique(self):
        self.texte_historique.delete("1.0", tk.END)
        if not self.moteur.historique:
            self.texte_historique.insert(tk.END, "Historique vide.")
        else:
            self.texte_historique.insert(tk.END, "\n".join(self.moteur.historique))

    def effacer_historique(self):
        self.moteur.historique.clear()
        self.actualiser_historique()

    # ------------------------------------------------------------------
    # Divers
    # ------------------------------------------------------------------
    def _verifier_dependances(self):
        manquants = []
        if not HAS_SYMPY:
            manquants.append("sympy")
        if not HAS_NUMPY:
            manquants.append("numpy")
        if not HAS_MATPLOTLIB:
            manquants.append("matplotlib")
        if manquants:
            self.status.config(text=f"Dépendances manquantes : {', '.join(manquants)}")

    def run(self):
        self.root.mainloop()


def main():
    root = tk.Tk()
    app = MathCalcApp(root)
    app.run()


if __name__ == "__main__":
    main()
