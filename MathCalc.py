#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MathCalc - Calculatrice Scientifique Avancée
Application desktop moderne, rapide et accessible à tous (enfants 6+ et adultes).
Résout mathématiques, statistiques et physique avec explications en français.

Dépendances : tkinter (stdlib), sympy, numpy, matplotlib
"""

from __future__ import annotations

import math
import cmath
import re
import unicodedata
from statistics import NormalDist
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font as tkfont
from typing import Optional, List, Dict, Any, Union, Tuple
from bibliotheque_scientifique import CONSTANTES as CONSTANTES_SI, CONSTANTES_ALIAS, FORMULES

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
# INTERPRÈTEUR DE LANGAGE NATUREL (NLP) - Comprend le français courant
# ===========================================================================
class InterpreteurNaturel:
    """
    Analyse une phrase en français et la convertit en commande technique
    comprise par le moteur de calcul. Redirige vers le bon domaine.
    """

    def __init__(self, moteur: MoteurCalcul):
        self.moteur = moteur

    def interpreter(self, phrase: str) -> Tuple[Optional[str], Optional[str], Optional[dict]]:
        """
        Retourne (domaine, commande_technique, params_optionnel) ou (None, None, None) si non reconnu.
        params_optionnel contient des données supplémentaires (bornes d'intégrale, etc.)
        """
        p = phrase.strip()
        basse = p.lower()

        normalized_question = unicodedata.normalize("NFD", basse)
        normalized_question = "".join(
            char for char in normalized_question if unicodedata.category(char) != "Mn"
        )
        if ("vitesse" in normalized_question and "lumiere" in normalized_question
                and any(word in normalized_question
                        for word in ("accelere", "acceleration"))):
            return ("physique_relativiste", p, None)

        if ("vitesse du son" in basse
                and any(word in basse for word in ("accélère", "accelere", "accélération", "acceleration"))):
            return ("physique_scenario", p, None)

        if (any(word in normalized_question for word in (
                "boule", "bille", "urne", "sac", "tirage", "tirer"))
                and any(color in normalized_question for color in (
                    "bleu", "bleue", "rouge", "vert", "verte", "noir", "noire"))
                and any(word in normalized_question for word in (
                    "remplace", "remplacer", "probabilite", "pourcentage", "reste"))):
            return ("urne", p, None)

        # Une même demande peut contenir plusieurs objectifs : calculer les
        # zéros d'une fonction et la tracer. Ce scénario doit rester atomique.
        if (any(m in basse for m in ["tracer", "graphique", "courbe"])
                and any(m in basse for m in ["racine", "zéro", "zero", "f(x)=0", "f(x) = 0"])
                and re.search(r"(?:f\s*\(\s*x\s*\)|y)\s*=", basse)):
            return ("fonction_analyse", p, None)

        if any(mot in basse for mot in (
            "bibliothèque", "bibliotheque", "liste des formules", "formules disponibles",
            "constantes disponibles", "référentiel physique", "referentiel physique",
        )):
            return ("reference", p, None)
        if basse.startswith("formule de") or basse.startswith("formule pour"):
            return ("reference", p, None)

        # ---------- TRIGONOMÉTRIE ----------
        if ("trigonom" in basse
                or re.search(r"\b(?:sin|cos|tan|asin|acos|atan|cot|sec|csc)\s*\(", basse)
                or re.search(r"\b(?:sin|cos|tan)\s+[-+]?\d", basse)
                or any(term in basse for term in (
                    "degrés en radians", "degres en radians",
                    "radians en degrés", "radians en degres",
                ))):
            return ("trig", p, None)

        # ---------- ÉQUATIONS ----------
        if any(m in basse for m in ["équation", "equation", "résous", "resous", "résoudre", "resoudre", "trouve x", "trouver x"]):
            expr = self._extraire_equation(p)
            if expr:
                return ("equation", expr, None)
            return ("equation", p, None)

        # ---------- DÉRIVÉE ----------
        if any(m in basse for m in ["dérivée", "derivee", "dériver", "deriver", "dérivée de", "derivee de", "d/dx"]):
            expr = self._extraire_expression_math(p)
            if expr:
                return ("derivee", expr, None)
            return ("derivee", p, None)

        # ---------- INTÉGRALE ----------
        if any(m in basse for m in ["intégrale", "integrale", "intégrer", "integrer", "∫", "aire sous", "primitive"]):
            bornes = self._extraire_bornes_integrale(p)
            if bornes:
                expr, a, b = bornes
                return ("integrale", f"{expr}, {a}, {b}", None)
            expr = self._extraire_expression_math(p)
            if expr:
                return ("integrale", expr, None)
            return ("integrale", p, None)

        # ---------- STATISTIQUES ----------
        if (basse.startswith("stats")
                or any(m in basse for m in ["moyenne", "moyenne de", "calcule la moyenne"])):
            expr = self._extraire_nombres(p)
            if expr:
                return ("stats", f"stats {expr}", None)
        if any(m in basse for m in [
            "variance", "variance de", "écart-type", "ecart-type", "statistiques",
            "statistiques de", "quartile", "quantile", "coefficient de variation",
            "asymétrie", "skewness", "kurtosis", "intervalle de confiance",
        ]):
            expr = self._extraire_nombres(p)
            if expr:
                return ("stats", f"stats {expr}", None)
        if any(m in basse for m in ["régression", "regression", "régression linéaire", "regression lineaire"]):
            return ("regression", p, None)
        if any(m in basse for m in ["corrélation", "correlation", "spearman", "pearson"]):
            return ("regression", p, None)
        if any(m in basse for m in ["binomiale", "binom", "loi binomiale", "probabilité binomiale", "probabilite binomiale"]):
            return ("binom", p, None)
        if any(m in basse for m in ["poisson", "loi de poisson"]):
            return ("poisson", p, None)
        if any(m in basse for m in ["hypergéométrique", "hypergeometrique", "tirage sans remise"]):
            return ("hypergeometrique", p, None)
        if any(m in basse for m in ["bayes", "bayésien", "bayesien"]):
            return ("bayes", p, None)
        if any(m in basse for m in ["normale", "loi normale", "gaussienne", "densité normale", "densite normale"]):
            return ("normale", p, None)

        # ---------- PHYSIQUE - CINÉMATIQUE / DYNAMIQUE ----------
        if any(any(mot in basse for mot in formule["mots"]) for formule in FORMULES.values()):
            return ("physique", p, None)
        if any(m in basse for m in ["cinématique", "cinematique", "mouvement rectiligne", "mru", "mrua", "projectile", "pendule"]):
            return ("cinema", p, None)
        if any(m in basse for m in ["force", "poids", "énergie cinétique", "energie cinetique", "énergie potentielle", "energie potentielle",
                                    "travail", "puissance", "impulsion", "élastique", "elastique", "newton"]):
            return ("dyn", p, None)

        # ---------- PHYSIQUE - QUANTIQUE ----------
        if any(m in basse for m in ["quantique", "quant", "particule dans une boîte", "particule dans une boite", "boîte", "boite",
                                    "oscillateur harmonique", "hydrogène", "hydrogene", "heisenberg", "incertitude"]):
            return ("quant", p, None)

        # ---------- PHYSIQUE - ONDES / ÉNERGIE ----------
        if any(m in basse for m in ["vitesse d'onde", "vitesse donde", "doppler", "interférence", "interference", "franges",
                                    "rendement", "énergie thermique", "energie thermique", "énergie électrique", "energie electrique",
                                    "effet joule", "joule", "chaleur"]):
            return ("onde", p, None)

        # ---------- MATHS AVANCÉES - MATRICES ----------
        if any(m in basse for m in ["matrice", "matrices", "déterminant", "determinant", "inverse de matrice", "rang de matrice",
                                    "valeurs propres", "trace de matrice"]):
            return ("matrice", p, None)

        # ---------- OUTILS - CONVERSION ----------
        if any(m in basse for m in ["convertir", "conversion", "en mètres", "en cm", "en kg", "en secondes", "unité"]):
            return ("conversion", p, None)

        # ---------- OUTILS - CONSTANTES ----------
        if any(m in basse for m in ["constante", "valeur de la constante", "vitesse de la lumière", "constante de planck",
                                    "constante de gravitation", "nombre d'avogadro",
                                    "vitesse du son"]):
            return ("constante", p, None)

        # Intention générique en dernier : les domaines spécialisés passent avant.
        if (any(m in basse for m in ["combien font", "combien fait", "calcule", "calculer", "fais le calcul"])
                or "racine carrée" in basse or "racine carree" in basse):
            expr = self._extraire_expression_math(p)
            return ("calcul", expr or p, None)
        if re.fullmatch(r"[\d\s.+\-*/^()×÷,]+", p):
            return ("calcul", self._extraire_expression_math(p) or p, None)

        # ---------- GRAPHIQUE ----------
        if any(m in basse for m in ["tracer", "graphique", "courbe", "dessiner", "tracer la courbe", "représentation graphique"]):
            return ("graphique", p, None)

        return (None, None, None)

    # ------------------------------------------------------------------
    # Extraction helpers
    # ------------------------------------------------------------------
    def _extraire_expression_math(self, phrase: str) -> Optional[str]:
        """Tente d'extraire une expression mathématique d'une phrase naturelle."""
        basse = phrase.lower().replace("×", "*").replace("÷", "/").replace("−", "-")
        basse = basse.replace(",", ".")
        basse = re.sub(
            r"racine\s+carr(?:ée|ee)\s+de\s*(\d+(?:\.\d+)?|\([^)]+\))",
            r"sqrt(\1)", basse,
        )
        for words, symbol in (
            (r"\b(?:multiplié|multiplie)\s+par\b|\bfois\b", "*"),
            (r"\bdivisé\s+par\b|\bdivise\s+par\b", "/"),
            (r"\bplus\b", "+"), (r"\bmoins\b", "-"),
        ):
            basse = re.sub(words, symbol, basse)
        # Mots à supprimer (commandes en français)
        stopwords = [
            "combien font", "combien fait", "calcule", "calculer", "fais le calcul",
            "dérivée de", "derivee de", "dériver", "deriver", "d/dx",
            "intégrale de", "integrale de", "intégrer", "integrer",
            "résous", "resous", "résoudre", "resoudre", "trouve x", "trouver x",
            "équation", "equation", "pour", "le", "la", "les", "de", "du", "un", "une",
            "que", "quelle", "quelles", "quel", "quels", "est", "donne",
            "egal", "égale", "égaux", "égale à", "égale a",
            "de", "à", "a", "et", "avec", "sur", "dans",
        ]
        expr = basse
        for s in sorted(stopwords, key=len, reverse=True):
            expr = re.sub(r"(?<![a-z])" + re.escape(s) + r"(?![a-z])", " ", expr)
        # Garder uniquement caractères mathématiques
        expr = re.sub(r"[^\d\+\-\*\/\^\.\s\(\)a-z]", " ", expr)
        expr = re.sub(r"(?<=\d)\s+(?=\d)", " + ", expr)
        expr = re.sub(r"(\d)\s*([a-z])", r"\1*\2", expr)
        expr = re.sub(r"\s+", " ", expr).strip()
        if not expr:
            return None
        return expr if len(expr) > 0 else None

    def _extraire_equation(self, phrase: str) -> Optional[str]:
        """Extrait une équation d'une phrase naturelle."""
        basse = phrase.lower()
        # Chercher "égale à"
        if "égale à" in basse or "égale a" in basse:
            parties = re.split(r"égale à|égale a", basse)
            if len(parties) == 2:
                g = self._extraire_expression_math(parties[0])
                d = self._extraire_expression_math(parties[1])
                if g and d:
                    return f"{g} = {d}"
        if "=" in basse:
            # Nettoyer les deux côtés
            parties = basse.split("=", 1)
            g = self._extraire_expression_math(parties[0])
            d = self._extraire_expression_math(parties[1])
            if g and d:
                return f"{g} = {d}"
        # Sinon : expression seule = 0
        expr = self._extraire_expression_math(phrase)
        if expr:
            return f"{expr} = 0"
        return None

    def _extraire_bornes_integrale(self, phrase: str) -> Optional[Tuple[str, str, str]]:
        """Extrait expression et bornes d'une intégrale 'de X à Y'."""
        basse = phrase.lower()
        # Chercher "de X à Y" ou "de X a Y" avec notation scientifique
        m = re.search(r"de\s+(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)\s*(?:à|a)\s*(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)", basse)
        if not m:
            return None
        a, b = m.group(1), m.group(2)
        # Extraire l'expression : enlever les bornes et les mots-clés
        expr_phrase = basse
        # Retirer le motif "de X à Y" ou "de X a Y"
        expr_phrase = re.sub(r"de\s+-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?\s*(?:à|a)\s*-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", " ", expr_phrase)
        # Retirer les mots-clés d'intégrale
        for kw in ["intégrale", "integrale", "intégrer", "integrer", "∫", "aire sous", "primitive", "de"]:
            expr_phrase = expr_phrase.replace(kw, " ")
        expr_phrase = re.sub(r"\s+", " ", expr_phrase).strip()
        # Nettoyer les caractères non mathématiques
        expr_phrase = re.sub(r"[^\d\+\-\*\/\^\.\,\s\(\)xyzabcxyz]", " ", expr_phrase)
        expr_phrase = re.sub(r"\s+", " ", expr_phrase).strip()
        if not expr_phrase:
            return None
        return (expr_phrase, a, b)

    def _extraire_nombres_ordres(self, phrase: str) -> List[str]:
        """Extrait les nombres dans l'ordre d'apparition (incluant notation scientifique)."""
        return re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", phrase)

    def _extraire_nombres(self, phrase: str) -> Optional[str]:
        """Extrait une liste de nombres d'une phrase."""
        nombres = re.findall(
            r"[-+]?(?:\d+(?:[.,]\d*)?|\.\d+)(?:[eE][-+]?\d+)?", phrase
        )
        if nombres:
            return " ".join(value.replace(",", ".") for value in nombres)
        return None

    def executer(self, domaine: str, commande: str, params: Optional[dict] = None) -> str:
        """Exécute la commande selon le domaine détecté."""
        m = self.moteur
        try:
            if domaine == "calcul":
                expr, val = m.evaluer_expression(commande)
                return f"{expr} = {m._fmt(val) if val is not None else val}"
            elif domaine == "fonction_analyse":
                return self._analyser_fonction(commande)
            elif domaine == "equation":
                return m.resoudre_equation(commande)
            elif domaine == "derivee":
                return m.calculer_derivee(f"derivee({commande})")
            elif domaine == "integrale":
                return m.calculer_integrale(f"integrale({commande})")
            elif domaine == "stats":
                return m.statistiques(f"stats {commande}")
            elif domaine == "regression":
                return m.regression_lineaire(commande)
            elif domaine == "binom":
                return m.probabilite_binomial(commande)
            elif domaine == "poisson":
                return m.probabilite_poisson(commande)
            elif domaine == "hypergeometrique":
                return m.probabilite_hypergeometrique(commande)
            elif domaine == "bayes":
                return m.probabilite_bayes(commande)
            elif domaine == "urne":
                return m.probabilite_urne(commande)
            elif domaine == "normale":
                return m.probabilite_normale(commande)
            elif domaine == "trig":
                return m.trigonometrie(commande)
            elif domaine == "physique":
                return m.physique_naturelle(commande)
            elif domaine == "physique_scenario":
                return m.scenario_vitesse_son(commande)
            elif domaine == "physique_relativiste":
                return m.scenario_vitesse_lumiere(commande)
            elif domaine == "reference":
                return m.bibliotheque_reference(commande)
            elif domaine == "cinema":
                return m.physique_cinematique(commande)
            elif domaine == "dyn":
                # Construire la commande technique à partir des nombres détectés
                nums = self._extraire_nombres_ordres(commande)
                basse = commande.lower()
                if "énergie cinétique" in basse or "energie cinetique" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn ec {nums[0]} {nums[1]}")
                if "poids" in basse:
                    if len(nums) >= 1:
                        return m.physique_dynamique(f"dyn poids {nums[0]}")
                if "force" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn force {nums[0]} {nums[1]}")
                if "énergie potentielle" in basse or "energie potentielle" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn ep {nums[0]} {nums[1]}")
                if "travail" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn travail {nums[0]} {nums[1]}")
                if "puissance" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn puissance {nums[0]} {nums[1]}")
                if "impulsion" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn impulsion {nums[0]} {nums[1]}")
                if "élastique" in basse or "elastique" in basse:
                    if len(nums) >= 2:
                        return m.physique_dynamique(f"dyn elastique {nums[0]} {nums[1]}")
                return m.physique_dynamique(commande)
            elif domaine == "quant":
                nums = self._extraire_nombres_ordres(commande)
                basse = commande.lower()
                if "boîte" in basse or "boite" in basse:
                    if len(nums) >= 3:
                        return m.physique_quantique(f"quant boite {int(float(nums[0]))} {nums[1]} {nums[2]}")
                if "harmonique" in basse or "oscillateur" in basse:
                    if len(nums) >= 3:
                        return m.physique_quantique(f"quant harmonique {int(float(nums[0]))} {nums[1]} {nums[2]}")
                if "hydrogène" in basse or "hydrogene" in basse:
                    if len(nums) >= 1:
                        return m.physique_quantique(f"quant hydrogene {int(float(nums[0]))}")
                if "heisenberg" in basse or "incertitude" in basse:
                    if len(nums) >= 2:
                        return m.physique_quantique(f"quant heisenberg {nums[0]} {nums[1]}")
                return m.physique_quantique(commande)
            elif domaine == "onde":
                return m.physique_ondes_energie(commande)
            elif domaine == "matrice":
                if any(a in commande.lower() for a in {".det", ".inv", ".rang", ".prop", ".trace"}):
                    return m.analyse_matrice(commande)
                return m.operation_matrice_avancee(commande)
            elif domaine == "conversion":
                return m.convertir_unites(commande)
            elif domaine == "constante":
                return m.bibliotheque_reference(commande)
            elif domaine == "graphique":
                return "Utilisez l'onglet Graphiques pour tracer f(x)."
            else:
                return f"Je n'ai pas compris la demande : {commande}"
        except Exception as exc:
            if domaine in {"physique", "physique_scenario", "dyn", "cinema", "quant", "onde"}:
                return (
                    "Je ne peux pas terminer ce calcul avec ces données. "
                    f"Vérifiez les valeurs et les unités : {exc}"
                )
            return f"Le calcul n’a pas abouti : {exc}. Vérifiez la syntaxe et les valeurs saisies."

    def _analyser_fonction(self, question: str) -> str:
        """Analyse une demande composée : définition de f(x), zéros et graphe."""
        match = re.search(
            r"(?:f\s*\(\s*x\s*\)|y)\s*=\s*(.+?)(?=\s+(?:(?:et\s+)?(?:trouve|donne|calcule|résous|resous))|[,;]|$)",
            question, flags=re.IGNORECASE,
        )
        if not match:
            return "Je n’ai pas trouvé la définition de f(x). Écrivez par exemple : f(x) = x^2 - 4."
        expr_text = match.group(1).strip().rstrip(".")
        expr_text = self.moteur._normaliser(expr_text)
        if not HAS_SYMPY:
            return "Le calcul formel est indisponible : installez SymPy pour calculer les zéros."
        x = sp.Symbol("x", real=True)
        try:
            expr = sp.sympify(expr_text, locals={"x": x})
            if x not in expr.free_symbols:
                raise ValueError("la fonction doit dépendre de x")
            zeros = sp.solve(sp.Eq(expr, 0), x)
            if not zeros:
                zeros_text = "Aucun zéro exact n’a été trouvé."
            else:
                real_lines, complex_lines = [], []
                for root in zeros:
                    numeric = complex(sp.N(root))
                    if abs(numeric.imag) < 1e-10:
                        exact = sp.sstr(root)
                        real_lines.append(
                            f"x = {exact}" if len(exact) <= 28
                            else f"x ≈ {numeric.real:.8g}"
                        )
                    else:
                        complex_lines.append(
                            f"x ≈ {numeric.real:.8g} {numeric.imag:+.8g}i"
                        )
                sections = []
                if real_lines:
                    sections.append("Zéros réels :\n" + "\n".join(real_lines))
                if complex_lines:
                    sections.append("Zéros complexes :\n" + "\n".join(complex_lines))
                zeros_text = "\n".join(sections)
            factored = sp.factor(expr)
            return (
                f"Fonction analysée : f(x) = {sp.sstr(expr)}\n"
                f"Factorisation : f(x) = {sp.sstr(factored)}\n\n"
                f"Résolution de f(x) = 0 :\n{zeros_text}\n\n"
                "Le graphique de la fonction est affiché ci-dessous."
            )
        except Exception as exc:
            return f"Impossible d’analyser f(x) = {expr_text} : {exc}"


# ===========================================================================
# PALETTE MODERNE ET LUMINEUSE (accessible enfants + adultes)
# ===========================================================================
C = {
    "bg":        "#f3f6fb",
    "surface":   "#ffffff",
    "primary":   "#3346a8",   # indigo sobre, contraste élevé
    "primary_d": "#26357f",
    "secondary": "#0f9d8a",   # accent sarcelle
    "accent":    "#0f9d8a",
    "warn":      "#f59e0b",   # orange
    "danger":    "#ef4444",   # rouge
    "text":      "#162238",
    "text_m":    "#64748b",
    "border":    "#d9e2ef",
    "card":      "#f1f5f9",
    "success":   "#22c55e",
}

# ===========================================================================
# MOTEUR DE CALCUL (robuste, rapide, cache)
# ===========================================================================
class MoteurCalcul:
    CONSTANTES: Dict[str, float] = {
        **{key: data["valeur"] for key, data in CONSTANTES_SI.items()},
        "pi": math.pi, "euler": math.e,
    }
    UNITES_LONGUEUR = {"nm":1e-9,"µm":1e-6,"um":1e-6,"mm":1e-3,"cm":1e-2,"dm":1e-1,
                       "m":1.0,"dam":1e1,"hm":1e2,"km":1e3,"pouce":0.0254,"pied":0.3048,
                       "yard":0.9144,"mile":1609.344}
    UNITES_MASSE = {"mg":1e-6,"cg":1e-5,"dg":1e-4,"g":1e-3,"hg":1e-2,"kg":1.0,"t":1e3,
                    "livre":0.45359237,"once":0.0283495231}
    UNITES_TEMPS = {"ns":1e-9,"µs":1e-6,"us":1e-6,"ms":1e-3,"s":1.0,"min":60.0,
                    "h":3600.0,"j":86400.0}

    def __init__(self) -> None:
        self.mode_degres: bool = True
        self.dernier_resultat: Optional[float] = None
        self.historique: List[str] = []
        self._cache: Dict[str, Any] = {}

    # ---- formatage rapide ----
    @staticmethod
    def _fmt(n: Any) -> str:
        try:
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
        except Exception:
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
    # Expression simple (rapide, sécurisé)
    # ------------------------------------------------------------------
    def evaluer_expression(self, entree: str) -> Tuple[str, Optional[float]]:
        expr = entree
        for old, new in {"pi":"pi","π":"pi","e":"e","sqrt":"sqrt","√":"sqrt","ln":"log"}.items():
            expr = expr.replace(old, new)
        ctx = {
            "sin":self._sin,"cos":self._cos,"tan":self._tan,
            "asin":self._asin,"acos":self._acos,"atan":self._atan,
            "sinh":math.sinh,"cosh":math.cosh,"tanh":math.tanh,
            "log":math.log10,"ln":math.log,"log10":math.log10,
            "exp":math.exp,"sqrt":math.sqrt,"abs":abs,
            "fact":math.factorial,"factoriel":math.factorial,
            "pi":math.pi,"e":math.e,
            "ans": self.dernier_resultat if self.dernier_resultat is not None else 0,
        }
        ctx.update(self.CONSTANTES)
        try:
            r = eval(expr, {"__builtins__":{}}, ctx)
        except Exception:
            expr2 = re.sub(r"(\d)([a-zA-Z])", r"\1*\2", entree).replace("^","**")
            try:
                r = eval(expr2, {"__builtins__":{}}, ctx)
                entree = expr2
            except Exception as exc:
                raise ValueError(f"Impossible d'évaluer : {exc}")
        self.dernier_resultat = float(r) if isinstance(r,(int,float)) else None
        return entree.replace("**","^"), self.dernier_resultat

    # ------------------------------------------------------------------
    # Équations (1er, 2nd degré, n-inconnues)
    # ------------------------------------------------------------------
    def resoudre_equation(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis (pip install sympy)."
        eq = self._normaliser(entree)
        if "=" not in eq:
            return "Ce n'est pas une équation (signe '=' manquant)."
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
        lignes.append(f"Regroupement : ⇔ {expr} = 0")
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
                        f"a = {self._fmt(af)},  b = {self._fmt(bf)}",
                        f"x = -({self._fmt(bf)}) / {self._fmt(af)} = {self._fmt(x)}",
                        f"\n✅ Résultat : {var} = {self._fmt(x)}",
                    ]
                    res = f"{var} = {self._fmt(x)}"
                else:
                    try:
                        sol = sp.solve(sp.Eq(expr, 0), var)[0]
                        lignes += ["Résolution formelle", f"{var} = {sol}",
                                   f"\n✅ Résultat : {var} = {sol}"]
                        res = f"{var} = {sol}"
                    except Exception as exc2:
                        return f"Erreur : {exc2}"
            elif degre == 2:
                a, b, c = (expr.coeff(var, i) for i in (2, 1, 0))
                af, bf, cf = self._nombre(a), self._nombre(b), self._nombre(c)
                if af is None or bf is None or cf is None or abs(af) < 1e-12:
                    try:
                        sols = sp.solve(sp.Eq(expr, 0), var)
                        lignes.append("Type : second degré (formel)")
                        for s in sols:
                            lignes.append(f"  {var} = {s}")
                        res = ", ".join(f"{var}={s}" for s in sols)
                    except Exception as exc2:
                        return f"Erreur : {exc2}"
                else:
                    delta = bf * bf - 4 * af * cf
                    lignes += [
                        "Type : second degré (ax² + bx + c = 0)",
                        f"a = {self._fmt(af)},  b = {self._fmt(bf)},  c = {self._fmt(cf)}",
                        f"Δ = b² - 4ac = ({self._fmt(bf)})² - 4 × ({self._fmt(af)}) × ({self._fmt(cf)}) = {self._fmt(delta)}",
                    ]
                    if delta < -1e-12:
                        r = cmath.sqrt(delta)
                        x1, x2 = (-bf - r) / (2 * af), (-bf + r) / (2 * af)
                        lignes += ["Δ < 0 : pas de solution réelle (complexes)",
                                   f"x₁ = {self._fmt(x1)}", f"x₂ = {self._fmt(x2)}",
                                   f"\n✅ Résultat : x₁ = {self._fmt(x1)},  x₂ = {self._fmt(x2)} (complexes)"]
                        res = f"complexes : {x1}, {x2}"
                    elif abs(delta) < 1e-12:
                        x = -bf / (2 * af)
                        lignes += ["Δ = 0 : solution double",
                                   f"x = -b/(2a) = -({self._fmt(bf)}) / (2 × {self._fmt(af)}) = {self._fmt(x)}",
                                   f"\n✅ Résultat : {var} = {self._fmt(x)} (double)"]
                        res = f"{var} = {self._fmt(x)} (double)"
                    else:
                        rd = math.sqrt(delta)
                        x1, x2 = (-bf - rd) / (2 * af), (-bf + rd) / (2 * af)
                        lignes += [
                            "Δ > 0 : deux solutions réelles distinctes",
                            f"x₁ = (-b - √Δ)/(2a) = ({self._fmt(-bf)} - √{self._fmt(delta)}) / (2 × {self._fmt(af)}) = {self._fmt(x1)}",
                            f"x₂ = (-b + √Δ)/(2a) = ({self._fmt(-bf)} + √{self._fmt(delta)}) / (2 × {self._fmt(af)}) = {self._fmt(x2)}",
                            f"\n✅ Résultat : x₁ = {self._fmt(x1)},  x₂ = {self._fmt(x2)}",
                        ]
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
                lignes.append("Système à n-inconnues (formel)")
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
        parties = [p.strip() for p in entree.replace("système","").replace("systeme","").split(";") if p.strip()]
        if len(parties) < 2:
            return "Syntaxe : eq1 ; eq2 ; ... ; eqn"
        symboles = set(); eqs = []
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
        texte = "\n".join(lignes) + f"\n\n✅ Résultat : {res}"
        self._enregistrer(entree, texte, res)
        return texte

    # ------------------------------------------------------------------
    # Dérivée / Intégrale
    # ------------------------------------------------------------------
    def calculer_derivee(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        x = sp.symbols("x")
        expr_str = self._extraire(entree, {"derivee","dérivée","deriver","d/dx"})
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
                    grad = terme[0][0]; coef = terme[1]
                    if grad == 0:
                        lignes.append(f"  • d/dx[{coef}] = 0 (constante)")
                    elif grad == 1:
                        lignes.append(f"  • d/dx[{coef}*x] = {coef}")
                    else:
                        lignes.append(f"  • d/dx[{coef}*x^{grad}] = {coef*grad}*x^{grad-1}")
        except Exception:
            pass
        lignes.append(f"\n✅ Résultat : f'(x) = {der}")
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"f'(x) = {der}")
        return texte

    def calculer_integrale(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        x = sp.symbols("x")
        contenu = self._extraire(entree, {"integrale","intégrale","∫"})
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
                       "", "C = constante d'intégration.",
                       f"\n✅ Résultat : ∫{expr}dx = {prim} + C"]
            res = f"∫{expr}dx = {prim} + C"
        else:
            try:
                a, b = sp.sympify(parties[1]), sp.sympify(parties[2])
                val = sp.integrate(expr, (x, a, b))
                lignes += [f"Définie de {a} à {b} :",
                           f"  ∫_{a}^{b} {expr} dx",
                           f"  Primitive F(x) = {prim}",
                           f"  = F({b}) - F({a}) = {val}",
                           "", f"✅ Résultat : {val}"]
                res = f"∫_{a}^{b} = {val}"
            except Exception as exc:
                return f"Bornes invalides : {exc}"
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, res)
        return texte

    def trigonometrie(self, entree: str) -> str:
        """Simplification, évaluation exacte et résolution générale d’équations trigonométriques."""
        if not HAS_SYMPY:
            return "Le calcul trigonométrique formel nécessite SymPy."
        q = entree.strip()
        lower = q.lower()
        if "degrés en radians" in lower or "degres en radians" in lower:
            numbers = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", q)
            if not numbers:
                return "Indiquez la mesure en degrés."
            angle = sp.Rational(numbers[0]) * sp.pi / 180
            return f"{numbers[0]}° = {sp.sstr(sp.simplify(angle))} rad."
        if "radians en degrés" in lower or "radians en degres" in lower:
            angle = re.search(r"([-+]?[\d.]+)\s*\*?\s*pi(?:\s*/\s*(\d+))?", lower)
            if angle:
                coefficient = float(angle.group(1))
                denominator = float(angle.group(2) or 1)
                degrees = coefficient * 180 / denominator
            else:
                numbers = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", q)
                if not numbers:
                    return "Indiquez l’angle en radians."
                degrees = math.degrees(float(numbers[0]))
            return f"{q} = {self._fmt(degrees)}°."

        if "=" in q:
            left_text, right_text = q.split("=", 1)
            left_text = re.sub(
                r"(?i)^\s*(?:résous|resous|résoudre|resoudre|équation|equation)\s+",
                "", left_text,
            )
            left_text, right_text = self._normaliser(left_text), self._normaliser(right_text)
            x = sp.Symbol("x", real=True)
            try:
                lhs = sp.sympify(left_text, locals={"x": x})
                rhs = sp.sympify(right_text, locals={"x": x})
                variables = (lhs.free_symbols | rhs.free_symbols)
                if len(variables) != 1:
                    return "L’équation trigonométrique doit contenir une seule inconnue."
                variable = next(iter(variables))
                solutions = sp.solveset(sp.Eq(lhs, rhs), variable, domain=sp.S.Reals)
                interval = re.search(
                    r"\bentre\s+([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:\s*\*?\s*pi(?:/\d+)?)?)"
                    r"\s+et\s+([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:\s*\*?\s*pi(?:/\d+)?)?)",
                    lower,
                )
                if interval:
                    bounds = []
                    for value in interval.groups():
                        value = value.replace(" ", "").replace("^", "**")
                        bounds.append(sp.sympify(value, locals={"pi": sp.pi}))
                    solutions = solutions.intersect(sp.Interval(bounds[0], bounds[1]))
                return (
                    f"Équation : {lhs} = {rhs}\n"
                    "L’angle x est en radians ; les solutions périodiques sont conservées.\n"
                    f"Ensemble des solutions : {sp.sstr(solutions)}"
                )
            except Exception as exc:
                return f"Impossible de lire l’équation trigonométrique : {exc}"

        expression = re.sub(
            r"(?i)^\s*(?:simplifie|simplifier|réduis|reduis|développe|developpe|"
            r"calcule|calculer|valeur exacte de|trigonométrie|trigonometrie)\s+",
            "", q,
        )
        expression = re.sub(
            r"\b(sin|cos|tan)\s+([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*°",
            r"\1(\2°)", expression, flags=re.IGNORECASE,
        )
        expression = self._normaliser(expression.replace("²", "**2").replace("³", "**3"))
        # En mode degrés, un argument numérique non marqué est interprété en degrés.
        if self.mode_degres:
            expression = re.sub(
                r"\b(sin|cos|tan)\(\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*°?\s*\)",
                lambda match: f"{match.group(1)}({match.group(2)}*pi/180)",
                expression, flags=re.IGNORECASE,
            )
        expression = re.sub(r"\bcot\(", "1/tan(", expression, flags=re.IGNORECASE)
        expression = re.sub(r"\bsec\(", "1/cos(", expression, flags=re.IGNORECASE)
        expression = re.sub(r"\bcsc\(", "1/sin(", expression, flags=re.IGNORECASE)
        try:
            expr = sp.sympify(expression, locals={
                "pi": sp.pi, "e": sp.E, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
                "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
            })
            if any(word in lower for word in ("développe", "developpe", "formule d’addition")):
                result = sp.expand_trig(expr)
                operation = "Développement trigonométrique"
            else:
                result = sp.trigsimp(expr)
                operation = "Simplification trigonométrique"
            numeric = sp.N(result)
            return (
                f"{operation}\nExpression : {sp.sstr(expr)}\n"
                f"Résultat exact : {sp.sstr(result)}\n"
                f"Valeur numérique : {sp.sstr(numeric)}"
            )
        except Exception as exc:
            return f"Expression trigonométrique invalide : {exc}"

    # ------------------------------------------------------------------
    # Matrices
    # ------------------------------------------------------------------
    def operation_matrice_avancee(self, entree: str) -> str:
        if not HAS_SYMPY:
            return "sympy requis."
        nettoye = entree.replace("matrice","").replace("matrix","").strip()
        nettoye_sympy = nettoye.replace("[[", "Matrix([[").replace("]]", "]])")
        try:
            expr = sp.sympify(nettoye_sympy)
        except Exception as exc:
            return f"Impossible d'interpréter : {exc}"
        lignes = [f"Opération : {nettoye}", ""]
        if isinstance(expr, sp.MatrixBase):
            lignes.append(f"✅ Résultat :\n{expr}")
            res = str(expr)
        else:
            lignes.append(f"✅ Résultat : {expr}")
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
            partie_mat = entree; action = ""
        if not partie_mat.lower().startswith("matrice"):
            return ("Syntaxe : matrice [[1,2],[3,4]].det()  |  .inv()  |  .rang()  |  .prop()  |  .trace()")
        corps = partie_mat[len("matrice"):].strip()
        try:
            mat = sp.Matrix(sp.sympify(corps))
        except Exception as exc:
            return f"Matrice invalide : {exc}"
        lignes = [f"Matrice :\n{mat}", ""]
        if action in {"det","déterminant",""}:
            lignes.append(f"Déterminant : {mat.det()}")
            res = f"det = {mat.det()}"
        elif action in {"inv","inverse"}:
            if mat.det() == 0:
                return "Matrice non inversible (déterminant nul)."
            lignes.append(f"Inverse :\n{mat.inv()}")
            res = f"inv = {mat.inv()}"
        elif action in {"rang","rank"}:
            lignes.append(f"Rang : {mat.rank()}")
            res = f"rang = {mat.rank()}"
        elif action in {"prop","propres","eigen"}:
            vals = mat.eigenvals()
            lignes.append("Valeurs propres :")
            for v, mult in vals.items():
                lignes.append(f"  λ = {v} (mult. {mult})")
            res = f"eigenvals = {vals}"
        elif action in {"trace","tr"}:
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
        donnees = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[-+]?\d+)?",
                             entree, flags=re.IGNORECASE)
        if not donnees:
            return "Syntaxe : stats 1 2 3 4 5"
        x = [float(d) for d in donnees]
        n = len(x)
        moyenne = sum(x) / n
        trie = sorted(x)
        mediane = trie[n//2] if n % 2 else (trie[n//2-1] + trie[n//2]) / 2
        variance = sum((v - moyenne)**2 for v in x) / n
        ecart_type = math.sqrt(variance)
        variance_echantillon = (
            sum((v - moyenne)**2 for v in x) / (n - 1) if n > 1 else None
        )
        ecart_type_echantillon = math.sqrt(variance_echantillon) if variance_echantillon is not None else None

        def quantile(probability):
            position = (n - 1) * probability
            low, high = math.floor(position), math.ceil(position)
            return trie[low] + (trie[high] - trie[low]) * (position - low)

        q1, q3 = quantile(.25), quantile(.75)
        mad = sorted(abs(value - mediane) for value in x)
        mad_value = (mad[n//2] if n % 2 else (mad[n//2-1] + mad[n//2])/2)
        if variance > 0:
            skewness = sum((value-moyenne)**3 for value in x) / (n * ecart_type**3)
            excess_kurtosis = sum((value-moyenne)**4 for value in x) / (n * variance**2) - 3
        else:
            skewness = excess_kurtosis = 0.0
        se = ecart_type_echantillon / math.sqrt(n) if n > 1 else None
        ci = (moyenne - 1.96*se, moyenne + 1.96*se) if se is not None else None
        lower_fence, upper_fence = q1 - 1.5*(q3-q1), q3 + 1.5*(q3-q1)
        outliers = [value for value in x if value < lower_fence or value > upper_fence]
        mini, maxi = min(x), max(x)
        lignes = [
            f"Série : {x}", f"Effectif n = {n}", "",
            f"Moyenne     = {self._fmt(moyenne)}",
            f"Médiane     = {self._fmt(mediane)}",
            f"Variance    = {self._fmt(variance)}",
            f"Écart-type  = {self._fmt(ecart_type)}",
            f"Variance échantillon (n−1) = {self._fmt(variance_echantillon) if variance_echantillon is not None else 'non définie (n=1)'}",
            f"Écart-type échantillon = {self._fmt(ecart_type_echantillon) if ecart_type_echantillon is not None else 'non défini (n=1)'}",
            f"Q1 / Q2 / Q3 = {self._fmt(q1)} / {self._fmt(mediane)} / {self._fmt(q3)}",
            f"IQR (Q3−Q1) = {self._fmt(q3-q1)}",
            f"Écart absolu médian (MAD) = {self._fmt(mad_value)}",
            f"Asymétrie (moment) = {self._fmt(skewness)}",
            f"Excès de kurtosis = {self._fmt(excess_kurtosis)}",
            f"Coefficient de variation = {self._fmt(ecart_type_echantillon/abs(moyenne)*100) if n > 1 and moyenne != 0 else 'non défini'} %",
            f"Erreur standard de la moyenne = {self._fmt(se) if se is not None else 'non définie'}",
            f"IC 95 % (approx. normale) = [{self._fmt(ci[0])}, {self._fmt(ci[1])}]" if ci else "IC 95 % : non défini (n=1)",
            f"Valeurs atypiques (règle 1,5×IQR) = {outliers if outliers else 'aucune'}",
            f"Minimum     = {self._fmt(mini)}",
            f"Maximum     = {self._fmt(maxi)}",
            f"Étendue     = {self._fmt(maxi - mini)}",
            "",
            f"✅ Résultat : moy={self._fmt(moyenne)}, méd={self._fmt(mediane)}, σ={self._fmt(ecart_type)}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"moy={moyenne}, sigma={ecart_type}")
        return texte

    def regression_lineaire(self, entree: str) -> str:
        couples = re.findall(r"\(?\s*([\-\d\.]+)\s*[,;]\s*([\-\d\.]+)\s*\)?", entree)
        if len(couples) < 2:
            return "Syntaxe : regression 1,2 ; 3,4 ; 5,6"
        X = [float(a) for a,_ in couples]; Y = [float(b) for _,b in couples]
        n = len(X)
        mx, my = sum(X)/n, sum(Y)/n
        num = sum((X[i]-mx)*(Y[i]-my) for i in range(n))
        den = sum((X[i]-mx)**2 for i in range(n))
        if abs(den) < 1e-12:
            return "Les x sont identiques : régression impossible."
        a = num/den; b = my - a*mx
        r_num = num
        r_den = math.sqrt(den * sum((Y[i]-my)**2 for i in range(n)))
        r = r_num/r_den if abs(r_den) > 1e-12 else 0
        predicted = [a*xv+b for xv in X]
        sse = sum((actual-estimate)**2 for actual, estimate in zip(Y, predicted))
        rmse = math.sqrt(sse/n)

        def ranks(values):
            order = sorted(range(len(values)), key=lambda idx: values[idx])
            result = [0.0] * len(values)
            i = 0
            while i < len(order):
                j = i + 1
                while j < len(order) and values[order[j]] == values[order[i]]:
                    j += 1
                rank = (i + 1 + j) / 2
                for pos in range(i, j):
                    result[order[pos]] = rank
                i = j
            return result
        rx, ry = ranks(X), ranks(Y)
        rxm, rym = sum(rx)/n, sum(ry)/n
        rank_num = sum((rx[i]-rxm)*(ry[i]-rym) for i in range(n))
        rank_den = math.sqrt(sum((v-rxm)**2 for v in rx)*sum((v-rym)**2 for v in ry))
        spearman = rank_num/rank_den if rank_den else 0
        lignes = [
            "Régression linéaire : y = ax + b",
            f"Points : {list(zip(X,Y))}", "",
            f"a (pente) = {self._fmt(a)}",
            f"b (ordonnée à l'origine) = {self._fmt(b)}",
            f"r (corrélation) = {self._fmt(r)}",
            f"ρ de Spearman = {self._fmt(spearman)}",
            f"R² = {self._fmt(r*r)}",
            f"RMSE = {self._fmt(rmse)}",
            f"Somme des carrés résiduels = {self._fmt(sse)}",
            "",
            f"✅ Résultat : y = {self._fmt(a)}x + {self._fmt(b)}",
        ]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"y={a}x+{b}, r={r}")
        return texte

    def probabilite_binomial(self, entree: str) -> str:
        q = entree.lower().replace(",", ".")
        numbers = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", q)
        if len(numbers) < 3:
            return "Indiquez n (essais), p (succès par essai) et k (succès demandés)."
        n_match = re.search(r"\bn\s*=\s*(\d+)", q) or re.search(
            r"\b(\d+)\s*(?:essais|tirages|lancers|tentatives)\b", q
        )
        p_match = re.search(r"\bp\s*=\s*(\d*\.?\d+)", q) or re.search(
            r"probabilit[ée]\s+de\s+succ[èe]s\s*(?:est\s*)?(?:de\s*)?(\d*\.?\d+)", q
        )
        k_match = re.search(r"\b(?:au plus|au moins|exactement|k\s*=)\s*(\d+)", q)
        interval_match = re.search(r"\bentre\s+(\d+)\s+et\s+(\d+)", q)
        if n_match and p_match and interval_match:
            n = int(n_match.group(1))
            p = float(p_match.group(1))
            k = int(interval_match.group(1))
            interval_high = int(interval_match.group(2))
        elif n_match and p_match and k_match:
            n = int(n_match.group(1))
            p = float(p_match.group(1))
            k = int(k_match.group(1))
            interval_high = None
        else:
            n, p, k = int(float(numbers[0])), float(numbers[1]), int(float(numbers[2]))
            interval_high = int(float(numbers[3])) if "entre" in q and len(numbers) >= 4 else None
        if not (0 <= p <= 1) or not (0 <= k <= n):
            return "Paramètres invalides (0≤p≤1, 0≤k≤n)."
        pmf = lambda i: math.comb(n, i) * p**i * (1-p)**(n-i)
        low_words = ("au plus", "maximum", "inférieur", "≤")
        high_words = ("au moins", "minimum", "supérieur", "≥")
        if interval_high is not None:
            low, high = k, interval_high
            if low < 0 or high > n or low > high:
                return "Pour l’intervalle binomial, il faut 0 ≤ borne basse ≤ borne haute ≤ n."
            prob = sum(pmf(i) for i in range(low, high+1))
            event = f"{low} ≤ X ≤ {high}"
            explanation = f"P({event}) = Σ C(n,i)pⁱ(1−p)ⁿ⁻ⁱ, pour i de {low} à {high}"
        elif any(word in q for word in low_words):
            prob = sum(pmf(i) for i in range(k+1))
            event = f"X ≤ {k}"
            explanation = f"P({event}) = Σ P(X=i), i=0…{k}"
        elif any(word in q for word in high_words):
            prob = sum(pmf(i) for i in range(k, n+1))
            event = f"X ≥ {k}"
            explanation = f"P({event}) = Σ P(X=i), i={k}…{n}"
        else:
            prob = pmf(k)
            event = f"X = {k}"
            explanation = f"P({event}) = C({n},{k}) p^{k}(1−p)^{n-k}"
        lignes = [f"Loi binomiale B(n={n}, p={p})",
                  f"Événement : {event}",
                  f"Formule : {explanation}",
                  f"Calcul numérique : {self._fmt(prob)}",
                  f"\nRésultat : P({event}) = {self._fmt(prob)} "
                  f"({self._fmt(prob*100)} %)"]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"P={prob}")
        return texte

    def probabilite_poisson(self, entree: str) -> str:
        numbers = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", entree)
        if len(numbers) < 2:
            return "Indiquez λ (moyenne d’occurrences) et k (nombre d’occurrences)."
        rate, k = float(numbers[0]), int(float(numbers[1]))
        if rate < 0 or k < 0 or float(numbers[1]) != k:
            return "La loi de Poisson exige λ ≥ 0 et un entier k ≥ 0."
        pmf = lambda i: math.exp(-rate) * rate**i / math.factorial(i)
        q = entree.lower()
        if any(word in q for word in ("au plus", "maximum", "inférieur", "≤")):
            prob = sum(pmf(i) for i in range(k+1))
            event = f"X ≤ {k}"
        elif any(word in q for word in ("au moins", "minimum", "supérieur", "≥")):
            prob = 1 - sum(pmf(i) for i in range(k))
            event = f"X ≥ {k}"
        else:
            prob = pmf(k)
            event = f"X = {k}"
        return (
            f"Loi de Poisson, λ = {self._fmt(rate)}.\n"
            f"P({event}) = " + (
                f"Σ exp(−λ)λⁱ/i!, i=0…{k}" if "≤" in event else
                f"1 − Σ P(X=i), i=0…{k-1}" if "≥" in event else
                f"exp(−λ)λ^{k}/{k}!"
            ) + f"\nRésultat : {self._fmt(prob)} ({self._fmt(prob*100)} %)"
        )

    def probabilite_hypergeometrique(self, entree: str) -> str:
        numbers = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", entree)
        if len(numbers) < 4:
            return "Indiquez N (population), K (succès dans la population), n (tirages), k (succès observés)."
        N, K, draws, k = map(lambda value: int(float(value)), numbers[:4])
        minimum = max(0, draws-(N-K)) if N > 0 else 0
        if not (N > 0 and 0 <= K <= N and 0 <= draws <= N
                and minimum <= k <= min(K, draws)):
            return "Paramètres invalides : 0≤K≤N, 0≤n≤N et 0≤k≤min(K,n)."
        pmf = lambda i: math.comb(K, i)*math.comb(N-K, draws-i)/math.comb(N, draws)
        query = entree.lower()
        if any(word in query for word in ("au plus", "maximum", "≤")):
            probability = sum(pmf(i) for i in range(max(0, draws-(N-K)), k+1))
            event = f"X ≤ {k}"
        elif any(word in query for word in ("au moins", "minimum", "≥")):
            probability = sum(pmf(i) for i in range(k, min(K, draws)+1))
            event = f"X ≥ {k}"
        else:
            probability = pmf(k)
            event = f"X = {k}"
        return (
            f"Loi hypergéométrique : N={N}, K={K}, n={draws} (tirage sans remise).\n"
            f"P({event}) = C(K,k)·C(N−K,n−k)/C(N,n), avec somme si l’événement est cumulatif.\n"
            f"Résultat : {self._fmt(probability)} ({self._fmt(probability*100)} %)"
        )

    def probabilite_bayes(self, entree: str) -> str:
        numbers = re.findall(r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*(%)?", entree)
        if len(numbers) < 3:
            return (
                "Indiquez la prévalence, la sensibilité et la spécificité "
                "(ex. Bayes 0.01 0.99 0.95)."
            )
        values = [
            float(value) / (100 if percent else 1)
            for value, percent in numbers[:3]
        ]
        prior, sensitivity, specificity = values
        if any(not 0 <= value <= 1 for value in (prior, sensitivity, specificity)):
            return "Prévalence, sensibilité et spécificité doivent être entre 0 et 1."
        query = entree.lower()
        if "négatif" in query or "negatif" in query:
            numerator = (1-sensitivity)*prior
            denominator = numerator + specificity*(1-prior)
            event = "maladie sachant un test négatif"
        else:
            numerator = sensitivity*prior
            denominator = numerator + (1-specificity)*(1-prior)
            event = "maladie sachant un test positif"
        if denominator == 0:
            return "Impossible : la probabilité de ce résultat de test est nulle."
        posterior = numerator/denominator
        return (
            f"Bayes : prévalence={prior:g}, sensibilité={sensitivity:g}, spécificité={specificity:g}.\n"
            f"P({event}) = P(test|maladie)·P(maladie) / P(test)\n"
            f"Résultat : {self._fmt(posterior)} ({self._fmt(posterior*100)} %)"
        )

    def probabilite_urne(self, entree: str) -> str:
        """Analyse un sac où les objets tirés sont retirés et remplacés par des objets blancs."""
        text = unicodedata.normalize("NFD", entree.lower())
        text = "".join(char for char in text if unicodedata.category(char) != "Mn")
        total_match = re.search(
            r"\b(?:contenant|contient|avec|sac de|urne de)\s*(\d+)\s*"
            r"(?:boules?|billes?|objets?)?", text
        )
        if not total_match:
            total_match = re.search(r"(\d+)\s*(?:boules?|billes?)\b", text)
        if not total_match:
            return "Précisez le nombre total initial de boules, par exemple : « sac de 100 boules »."
        total = int(total_match.group(1))
        if total <= 0:
            return "Le nombre total de boules doit être positif."

        colors = {
            "rouges": (r"(\d+(?:[.,]\d+)?)\s*%\s*(?:sont\s*)?roug", "rouge"),
            "vertes": (r"(\d+(?:[.,]\d+)?)\s*%\s*(?:sont\s*)?vert", "vert"),
            "noires": (r"(\d+(?:[.,]\d+)?)\s*%\s*(?:sont\s*)?noir", "noir"),
            "bleues": (r"(\d+(?:[.,]\d+)?)\s*%\s*(?:sont\s*)?bleu", "bleu"),
        }
        percentages = {}
        for color, (pattern, _) in colors.items():
            match = re.search(pattern, text)
            if match:
                percentages[color] = float(match.group(1).replace(",", "."))
        target = "bleues" if re.search(r"\bbleu(?:e|es|s)?\b", text) else None
        if not target:
            return "Précisez la couleur recherchée (par exemple « tirer une boule bleue »)."
        if target not in percentages:
            specified = sum(percentages.values())
            if specified > 100 + 1e-9:
                return f"Les pourcentages fournis totalisent {specified:g} %, ce qui dépasse 100 %."
            percentages[target] = 100 - specified
            derived = True
        else:
            derived = False
        if any(value < 0 or value > 100 for value in percentages.values()):
            return "Chaque pourcentage doit être compris entre 0 % et 100 %."
        total_percentage = sum(percentages.values())
        if total_percentage > 100 + 1e-9:
            return f"Les pourcentages fournis totalisent {total_percentage:g} %, ce qui dépasse 100 %."

        blue_count_exact = total * percentages[target] / 100
        if not math.isclose(blue_count_exact, round(blue_count_exact), abs_tol=1e-9):
            count_line = (
                f"Nombre théorique initial de boules bleues : {self._fmt(blue_count_exact)} "
                f"(un nombre de boules entier imposerait un arrondi ou des pourcentages approximatifs)."
            )
            maximum = math.floor(blue_count_exact)
        else:
            maximum = int(round(blue_count_exact))
            count_line = f"Nombre initial de boules bleues : {maximum}."
        probability = percentages[target] / 100
        replacement = bool(re.search(r"remplac\w*", text))
        lines = [
            f"Composition initiale : {total} boules.",
            f"Pourcentages indiqués : " + ", ".join(
                f"{name} {value:g} %" for name, value in percentages.items()
            ) + ".",
        ]
        if derived:
            lines.append(
                f"Part bleue restante : 100 % − {self._fmt(sum(value for name, value in percentages.items() if name != target))} % "
                f"= {self._fmt(percentages[target])} %."
            )
        lines.extend([
            count_line,
            f"Probabilité au premier tirage : {self._fmt(probability)} "
            f"({self._fmt(probability*100)} %).",
        ])
        if replacement:
            lines.append(
                f"Comme chaque boule tirée est remplacée par une boule blanche, "
                f"une boule bleue ne revient pas dans le sac : au maximum, on peut tirer "
                f"{maximum} boule(s) bleue(s) au total (si l’on poursuit les tirages jusqu’à épuisement des couleurs initiales)."
            )
            lines.append(
                "Le nombre de tirages n’étant pas précisé, on ne peut pas donner une probabilité "
                "cumulée sur un nombre fixe de tirages. La probabilité d’obtenir du bleu au tirage suivant "
                "dépend du contenu restant."
            )
        else:
            lines.append(
                "Sans remplacement, le maximum de tirages bleus distincts est le nombre initial de boules bleues."
            )
        answer = "\n".join(lines)
        self._enregistrer(entree, answer, f"bleues initiales={blue_count_exact:g}")
        return answer

    def probabilite_normale(self, entree: str) -> str:
        nums = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)", entree)
        is_standard = any(term in entree.lower() for term in (
            "normale centrée réduite", "normale centree reduite", "standard normal",
        ))
        if is_standard and nums:
            nums = [nums[0], "0", "1"]
        if len(nums) < 3:
            return "Indiquez x, la moyenne μ et l’écart-type σ (σ > 0)."
        q = entree.lower()
        if "entre" in q and len(nums) >= 4:
            a, b, mu, sigma = map(float, nums[:4])
            if a > b:
                return "La borne basse doit être inférieure à la borne haute."
            if sigma <= 0:
                return "σ doit être > 0."
            cdf = lambda z: .5*(1+math.erf((z-mu)/(sigma*math.sqrt(2))))
            prob = cdf(b) - cdf(a)
            return (f"Loi normale N(μ={mu}, σ={sigma}).\n"
                    f"P({a} ≤ X ≤ {b}) = Φ(({b}−μ)/σ) − Φ(({a}−μ)/σ)\n"
                    f"Résultat : {self._fmt(prob)} ({self._fmt(prob*100)} %)")
        if any(word in q for word in ("quantile", "percentile")):
            probability, mu, sigma = map(float, nums[:3])
            if not 0 < probability < 1 or sigma <= 0:
                return "Le quantile exige 0 < p < 1 et σ > 0."
            value = NormalDist(mu, sigma).inv_cdf(probability)
            return f"Quantile normal : xₚ = μ + σΦ⁻¹(p) = {self._fmt(value)}."
        x, mu, sigma = map(float, nums[:3])
        if sigma <= 0:
            return "σ doit être > 0."
        dens = (1/(sigma*math.sqrt(2*math.pi))) * math.exp(-0.5*((x-mu)/sigma)**2)
        z = (x-mu)/sigma
        cdf = .5*(1+math.erf(z/math.sqrt(2)))
        if any(word in q for word in ("au moins", "supérieur", "greater")):
            probability = 1-cdf
            event = f"P(X ≥ {x})"
        else:
            probability = cdf
            event = f"P(X ≤ {x})"
        lignes = [f"Loi normale N(μ={mu}, σ={sigma})",
                  f"Standardisation : z = (x−μ)/σ = {self._fmt(z)}",
                  f"Densité : f({x}) = {self._fmt(dens)}",
                  f"Fonction de répartition : Φ(z) = {self._fmt(cdf)}",
                  f"{event} = {self._fmt(probability)} ({self._fmt(probability*100)} %)"]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"f={dens}")
        return texte

    # ------------------------------------------------------------------
    # Physique avancée
    # ------------------------------------------------------------------
    def physique_naturelle(self, question: str) -> str:
        """Résout une relation du référentiel à partir de valeurs nommées ou ordonnées."""
        q = question.lower().replace("’", "'")
        formule = next(
            (f for f in FORMULES.values()
             if any(mot in q for mot in f["mots"])),
            None,
        )
        if formule is None:
            return "Je n’ai pas identifié de loi physique. Précisez la grandeur cherchée (force, énergie, distance, onde…)."

        number = r"([+-]?(?:\d+(?:[.,]\d*)?|\.\d+)(?:e[+-]?\d+)?)"
        unit_re = r"(kg|mg|g|t|km/h|cm/s|m/s(?:\^2|²)?|km|cm|mm|m|min|ms|h|s|sec|secondes?|khz|hz|kn|n|kj|j|kw|w|kv|v|ma|a|k|°c)"
        aliases = {
            "m": ("masse",),
            "v": ("vitesse", "rapidité"),
            "a": ("accélération", "acceleration"),
            "h": ("hauteur", "altitude"),
            "t": ("durée", "duree", "temps", "pendant"),
            "d": ("distance", "déplacement", "deplacement"),
            "f": ("fréquence", "frequence"),
            "lam": ("longueur d'onde", "longueur d’onde"),
            "F": ("force",),
            "W": ("travail",),
            "U": ("tension",),
            "I": ("courant", "intensité", "intensite"),
            "R": ("résistance", "resistance"),
            "c": ("capacité thermique massique",),
            "deltaT": ("variation de température", "écart de température", "delta t"),
        }
        output_aliases = {
            "P": ("poids",), "F": ("force",),
            "Ec": ("énergie cinétique", "energie cinetique"),
            "Ep": ("énergie potentielle", "energie potentielle"),
            "d": ("distance parcourue", "distance"), "W": ("travail",),
            "Q": ("chaleur", "énergie thermique", "energie thermique"),
            "E": ("énergie électrique", "energie electrique"),
        }
        values: Dict[str, float] = {}
        consumed_ranges = []
        for symbol in formule["variables"]:
            for alias in aliases.get(symbol, ()):
                pattern = (
                    r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
                    + r"\s*(?:(?:est|vaut)\s*)?(?:de\s*)?(?:=|:)?\s*"
                    + number + r"\s*(" + unit_re + r")?(?!\w)"
                )
                found = re.search(pattern, q, flags=re.IGNORECASE)
                if found:
                    value = float(found.group(1).replace(",", "."))
                    unit = found.group(2)
                    values[symbol] = self._vers_si(value, unit, formule["variables"][symbol][1])
                    consumed_ranges.append((found.start(1), found.end(2) if unit else found.end(1)))
                    break
        # Les constantes connues ne sont jamais demandées à l’utilisateur.
        if "g" in formule["variables"]:
            values["g"] = self.CONSTANTES["g"]
        if "c" in formule["variables"] and formule["nom"] == "Énergie potentielle de pesanteur":
            values["c"] = self.CONSTANTES["g"]

        output = formule["equation"].split("=", 1)[0].strip()
        output_value = None
        for alias in output_aliases.get(output, ()):
            pattern = (
                r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
                + r"\s*(?:(?:est|vaut)\s*)?(?:de\s*)?(?:=|:)?\s*"
                + number + r"\s*(" + unit_re + r")?(?!\w)"
            )
            found = re.search(pattern, q, flags=re.IGNORECASE)
            if found:
                output_value = self._vers_si(
                    float(found.group(1).replace(",", ".")), found.group(2),
                    formule["unite"],
                )
                consumed_ranges.append(
                    (found.start(1), found.end(2) if found.group(2) else found.end(1))
                )
                break
        interrogative = any(word in q for word in (
            "quelle", "quel", "combien", "trouve", "détermine", "determine",
            "calcule", "isole", "cherche",
        ))
        requested = next(
            (symbol for symbol in formule["variables"] if interrogative
             and any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", q)
                     for name in aliases.get(symbol, ()))),
            None,
        )

        # Complète les libellés avec les valeurs données dans le texte :
        # « masse 2 kg allant à 3 m/s » n’emploie pas forcément le mot vitesse.
        raw_matches = list(re.finditer(
            number + r"\s*(" + unit_re + r")?(?!\w)", q, re.IGNORECASE
        ))
        raw = [
            (float(found.group(1).replace(",", ".")), found.group(2))
            for found in raw_matches
            if not any(start <= found.start(1) < end for start, end in consumed_ranges)
        ]
        for symbol in formule["variables"]:
            if symbol == "g" or symbol in values:
                continue
            if raw:
                value, unit = raw.pop(0)
                values[symbol] = self._vers_si(value, unit, formule["variables"][symbol][1])

        left, right = formule["equation"].split("=", 1)
        output = left.strip()
        if output_value is not None:
            values[output] = output_value
        needed = [s for s in formule["variables"] if s not in values]
        if output_value is not None and len(needed) == 1:
            target = requested if requested in needed else needed[0]
            if not HAS_SYMPY:
                return "SymPy est requis pour isoler cette grandeur."
            try:
                symbols = {name: sp.Symbol(name) for name in [output, *formule["variables"]]}
                rhs = sp.sympify(right, locals=symbols)
                known = {symbols[name]: value for name, value in values.items()
                         if name in symbols and name != target}
                solutions = sp.solve(
                    sp.Eq(symbols[output], rhs).subs(known), symbols[target]
                )
                if not solutions:
                    return f"Aucune solution pour {target} avec ces valeurs."
                physical_candidates = []
                for candidate in solutions:
                    numeric = complex(sp.N(candidate))
                    if abs(numeric.imag) < 1e-10:
                        physical_candidates.append((numeric.real, candidate))
                if not physical_candidates:
                    return f"La grandeur demandée n’a pas de solution réelle : {solutions}."
                if target in {"m", "v", "t", "h", "d", "f", "lam"}:
                    nonnegative = [pair for pair in physical_candidates if pair[0] >= 0]
                    if nonnegative:
                        physical_candidates = nonnegative
                target_numeric, exact_solution = physical_candidates[0]
                solution = sp.N(exact_solution)
                target_value = target_numeric
                target_label, target_unit = formule["variables"][target]
                detail = " ; ".join(
                    f"{key} = {self._fmt(value)}"
                    for key, value in values.items() if key != target
                )
                answer = (
                    f"On isole {target_label} dans {formule['equation']}.\n"
                    f"Données : {detail}\n"
                    f"Étape : {target} = {sp.sstr(exact_solution)}\n"
                    f"Résultat : {target} = {self._fmt(target_value)} {target_unit}"
                )
                self._enregistrer(question, answer, answer.splitlines()[-1])
                return answer
            except Exception as exc:
                return f"Impossible d’isoler l’inconnue : {exc}"
        if needed:
            if requested and requested in needed and output_value is None:
                output_label = output_aliases.get(output, (output,))[0]
                missing_labels = [f"{output_label} ({formule['unite']})"]
                missing_labels.extend(
                    f"{formule['variables'][s][0]} ({formule['variables'][s][1]})"
                    for s in needed if s != requested
                )
                return f"Pour déterminer {aliases[requested][0]}, il faut : {', '.join(missing_labels)}."
            labels = ", ".join(
                f"{formule['variables'][s][0]} ({formule['variables'][s][1]})"
                for s in needed
            )
            return (
                f"Loi : {formule['nom']} — {formule['equation']}\n"
                f"Pour calculer {output}, il me manque : {labels}.\n"
                "Ajoutez ces valeurs avec leurs unités."
            )

        # Toutes les grandeurs d’entrée sont connues : calculer l’output.
        if not HAS_SYMPY:
            return "SymPy est requis pour évaluer les formules physiques."
        try:
            symbols = {name: sp.Symbol(name) for name in [output, *formule["variables"]]}
            rhs = sp.sympify(right, locals=symbols)
            substitutions = {symbols[name]: value for name, value in values.items()}
            result = float(sp.N(rhs.subs(substitutions)))
            substitution_text = right
            for name, value in sorted(values.items(), key=lambda pair: -len(pair[0])):
                substitution_text = re.sub(
                    r"\b" + re.escape(name) + r"\b", f"{value:g}", substitution_text
                )
            substitution_text = (substitution_text.replace("**", "^")
                                 .replace("*", " × ").replace("/", " ÷ "))
            substitution_text = re.sub(r"\s+", " ", substitution_text).strip()
            lines = [
                f"1. Relation : {formule['equation']}",
                "2. Valeurs utilisées (SI) : "
                + ", ".join(f"{name} = {value:g}" for name, value in values.items()),
                f"3. Substitution : {output} = {substitution_text}",
                f"4. Calcul : {output} = {self._fmt(result)} {formule['unite']}",
            ]
            answer = "\n".join(lines)
            self._enregistrer(question, answer, lines[-1])
            return answer
        except Exception as exc:
            return f"Erreur de calcul physique : {exc}"

    @staticmethod
    def _vers_si(value: float, unit: Optional[str], target: str) -> float:
        """Convertit les unités usuelles de saisie vers l’unité SI de la formule."""
        if not unit:
            return value
        unit = unit.lower().replace("²", "^2")
        conversions = {
            "kg": {"kg": 1, "g": .001, "mg": 1e-6, "t": 1000},
            "m": {"m": 1, "km": 1000, "cm": .01, "mm": .001},
            "m/s": {"m/s": 1, "km/h": 1/3.6, "cm/s": .01},
            "m/s²": {"m/s^2": 1, "m/s^2": 1},
            "s": {"s": 1, "sec": 1, "seconde": 1, "secondes": 1,
                  "ms": .001, "min": 60, "h": 3600},
            "Hz": {"hz": 1, "khz": 1000},
            "N": {"n": 1, "kn": 1000},
            "J": {"j": 1, "kj": 1000},
            "W": {"w": 1, "kw": 1000},
            "V": {"v": 1, "kv": 1000},
            "A": {"a": 1, "ma": .001},
            "K": {"k": 1, "°c": 1},
        }
        factors = conversions.get(target)
        if factors is None or unit not in factors:
            raise ValueError(f"unité « {unit} » incompatible avec une valeur attendue en {target}")
        return value * factors[unit]

    def bibliotheque_reference(self, question: str) -> str:
        """Expose le même référentiel qui alimente les calculs."""
        q = question.lower().replace("’", "'")
        if "constante" in q or any(alias in q for alias in CONSTANTES_ALIAS):
            raw = re.search(r"\bconstante\s+([A-Za-z][A-Za-z0-9_]*)", question)
            requested = raw.group(1) if raw else ""
            key = requested if requested in CONSTANTES_SI else requested.lower()
            for alias, canonical in CONSTANTES_ALIAS.items():
                if alias in q:
                    key = canonical
                    break
            if key in CONSTANTES_SI:
                item = CONSTANTES_SI[key]
                return f"{item['nom']} ({item['symbole']})\nValeur SI : {item['valeur']:.12g} {item['unite']}"
            rows = ["Constantes physiques disponibles (SI) :"]
            rows.extend(
                f"• {item['symbole']} — {item['nom']} : {item['valeur']:.8g} {item['unite']}"
                for item in CONSTANTES_SI.values()
            )
            return "\n".join(rows)

        matching = next(
            (item for item in FORMULES.values()
             if any(word in q for word in item["mots"])),
            None,
        )
        if matching:
            details = [f"{matching['nom']} : {matching['equation']}",
                       f"Résultat exprimé en {matching['unite']}."]
            details.extend(
                f"• {label} : {symbol} ({unit})"
                for symbol, (label, unit) in matching["variables"].items()
            )
            return "\n".join(details)
        rows = ["Bibliothèque de formules physiques (unités SI) :"]
        rows.extend(f"• {item['nom']} : {item['equation']} [{item['unite']}]"
                    for item in FORMULES.values())
        rows.append("\nExemple : « énergie cinétique, masse 2 kg, vitesse 3 m/s ».")
        return "\n".join(rows)

    def scenario_vitesse_son(self, question: str) -> str:
        """Résout les sous-questions usuelles d’un véhicule accélérant jusqu’au son."""
        normalized = unicodedata.normalize("NFD", question.lower())
        normalized = "".join(char for char in normalized
                             if unicodedata.category(char) != "Mn").replace("’", "'")
        number = r"([+-]?(?:\d+(?:[.,]\d*)?|\.\d+)(?:e[+-]?\d+)?)"
        initial = re.search(
            r"\b(?:v\s*1|vitesse\s+initiale|vitesse\s+de\s+depart)"
            r"\s*(?:=|:|est\s+de|de)?\s*" + number + r"\s*(km/h|kmh|m/s)",
            normalized,
        )
        if not initial:
            return (
                "Pour calculer le temps jusqu’à la vitesse du son, indiquez la vitesse initiale "
                "(par exemple V1 = 23 km/h)."
            )
        initial_value = float(initial.group(1).replace(",", "."))
        initial_unit = initial.group(2)
        v0 = self._vers_si(initial_value, initial_unit, "m/s")

        # Exemple : « accélère de 23 km/h toutes les 3 secondes ».
        increment = re.search(
            r"(?:accelere|acceleration)[^0-9+-]*" + number
            + r"\s*(km/h|kmh|km|m/s)?\s*(?:(?:tous|tout|toutes)\s+les|chaque)\s*"
            + number + r"\s*(?:secondes?|s)\b",
            normalized,
        )
        acceleration = None
        assumption = ""
        if increment:
            delta_unit = increment.group(2) or "km/h"
            if delta_unit == "km":
                delta_unit = "km/h"
            delta_v = self._vers_si(float(increment.group(1).replace(",", ".")),
                                    delta_unit, "m/s")
            interval = float(increment.group(3).replace(",", "."))
            if interval <= 0:
                return "La durée entre deux augmentations de vitesse doit être positive."
            acceleration = delta_v / interval
            if increment.group(2) in {None, "km"}:
                assumption = (
                    "Hypothèse explicite : « 23 km toutes les 3 s » est interprété comme "
                    "une hausse de 23 km/h toutes les 3 s."
                )
        else:
            direct = re.search(
                r"(?:acceleration|accelere)[^0-9+-]*" + number + r"\s*(m/s\^?2|m/s2)",
                normalized,
            )
            if direct:
                acceleration = float(direct.group(1).replace(",", "."))
        if acceleration is None or acceleration <= 0:
            return (
                "Je peux résoudre ce problème, mais il me faut l’accélération "
                "(par exemple « 23 km/h de plus toutes les 3 secondes » ou « 2 m/s² »)."
            )

        sound_speed = CONSTANTES_SI["vson"]["valeur"]
        gravity = self.CONSTANTES["g"]
        if v0 >= sound_speed:
            return (
                f"La vitesse initiale ({self._fmt(v0)} m/s) atteint déjà ou dépasse "
                f"la vitesse du son de référence ({sound_speed:g} m/s à 20 °C)."
            )
        elapsed = (sound_speed - v0) / acceleration
        longitudinal_g = acceleration / gravity
        resultant_g = math.sqrt(1 + longitudinal_g**2)
        steps = [
            f"1. Vitesse initiale : {initial_value:g} {initial_unit} = {self._fmt(v0)} m/s.",
            f"2. Accélération : a = Δv/Δt = {self._fmt(acceleration)} m/s².",
            f"3. Cible : vitesse du son dans l’air à 20 °C ≈ {sound_speed:g} m/s.",
            f"4. Temps : t = (vson − v₀)/a = {self._fmt(elapsed)} s "
            f"(≈ {self._fmt(elapsed/60)} min).",
            f"5. Accélération longitudinale : a/g = {self._fmt(longitudinal_g)} G.",
            f"G total apparent si l’accélération est horizontale : "
            f"√(1 + (a/g)²) ≈ {self._fmt(resultant_g)} G.",
        ]
        if assumption:
            steps.insert(0, assumption)
        steps.append(
            "Les masses de l’objet et du passager ne changent pas le temps ni le facteur G "
            "dans ce modèle ; elles seraient nécessaires pour calculer une force."
        )
        answer = "Problème interprété : accélération constante jusqu’à la vitesse du son.\n" + "\n".join(steps)
        self._enregistrer(question, answer, f"t={elapsed} s ; a/g={longitudinal_g} G")
        return answer

    def scenario_vitesse_lumiere(self, question: str) -> str:
        """Vérifie un scénario d’accélération relativiste vers c sans extrapolation newtonienne."""
        normalized = unicodedata.normalize("NFD", question.lower())
        normalized = "".join(char for char in normalized
                             if unicodedata.category(char) != "Mn").replace("’", "'")
        number = r"([+-]?(?:\d+(?:[.,]\d*)?|\.\d+)(?:e[+-]?\d+)?)"
        initial = re.search(
            r"\b(?:v\s*1|vitesse\s+initiale|vitesse\s+de\s+depart)"
            r"\s*(?:=|:|est\s+de|de)?\s*" + number + r"\s*(km/h|kmh|m/s)",
            normalized,
        )
        if not initial:
            return "Indiquez la vitesse initiale, par exemple « V1 = 30 km/h »."
        v0 = self._vers_si(float(initial.group(1).replace(",", ".")),
                           initial.group(2), "m/s")
        acceleration_match = re.search(
            r"(?:accelere|acceleration)[^0-9+-]*" + number
            + r"\s*(m/s\^?2|m/s2)", normalized
        )
        if not acceleration_match:
            return "Indiquez l’accélération en m/s² pour calculer le facteur G."
        acceleration = float(acceleration_match.group(1).replace(",", "."))
        if acceleration <= 0:
            return "L’accélération doit être positive pour ce scénario."

        c = CONSTANTES_SI["c"]["valeur"]
        g0 = self.CONSTANTES["g"]
        if v0 >= c:
            return "La vitesse initiale doit être inférieure à c pour un objet massif."
        gamma0 = 1 / math.sqrt(1 - (v0 / c) ** 2)
        longitudinal_g = acceleration / g0
        resultant_g = math.sqrt(1 + longitudinal_g**2)
        newtonian_time = (c - v0) / acceleration
        answer = "\n".join([
            "Vérification relativiste : un objet ayant une masse ne peut pas atteindre c.",
            f"1. Vitesse initiale : {initial.group(1)} {initial.group(2)} = {self._fmt(v0)} m/s.",
            f"2. c = {c:g} m/s ; le facteur de Lorentz initial vaut γ₀ = {gamma0:.12g}.",
            "3. À accélération propre finie, la vitesse s’approche de c asymptotiquement : "
            "le temps pour atteindre exactement c est infini, il n’existe pas d’instant « à la fin ».",
            f"4. En supposant que {self._fmt(acceleration)} m/s² est l’accélération propre ressentie, "
            f"la charge longitudinale vaut a/g₀ = {self._fmt(longitudinal_g)} G au début "
            "et reste la même pendant toute l’accélération.",
            f"5. Si l’accélération est horizontale, la résultante incluant la pesanteur vaut "
            f"√(1 + (a/g₀)²) = {self._fmt(resultant_g)} G.",
            "Hypothèse : les 20 m/s² sont l’accélération propre mesurée à bord. "
            "Si c’est l’accélération mesurée depuis la Terre, le facteur G ressenti varie "
            "avec la vitesse relativiste et le référentiel doit être précisé.",
            f"Contrôle : le calcul classique donnerait {self._fmt(newtonian_time)} s "
            f"(≈ {self._fmt(newtonian_time/86400)} jours), mais cette extrapolation "
            "est physiquement invalide car elle ferait atteindre c.",
        ])
        self._enregistrer(question, answer, "c non atteignable en temps fini")
        return answer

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
            x0, v, t = vals; x = x0 + v * t
            lignes += [f"Mouvement rectiligne uniforme (MRU)",
                       f"x₀ = {x0} m,  v = {v} m/s,  t = {t} s",
                       f"x(t) = x₀ + v·t = {x0} + {v}×{t} = {self._fmt(x)} m",
                       f"\n✅ Résultat : x = {self._fmt(x)} m"]
        elif typ == "mrua" and len(vals) == 4:
            x0, v0, a, t = vals
            x = x0 + v0 * t + 0.5 * a * t ** 2
            v = v0 + a * t
            lignes += [f"Mouvement rectiligne uniformément accéléré (MRUA)",
                       f"x₀ = {x0} m,  v₀ = {v0} m/s,  a = {a} m/s²,  t = {t} s",
                       f"x(t) = x₀ + v₀t + ½at² = {self._fmt(x)} m",
                       f"v(t) = v₀ + at = {self._fmt(v)} m/s",
                       f"\n✅ Résultat : x = {self._fmt(x)} m,  v = {self._fmt(v)} m/s"]
        elif typ == "proj" and len(vals) == 3:
            v0, angle_deg, t = vals
            angle = math.radians(angle_deg)
            vx = v0 * math.cos(angle); vy = v0 * math.sin(angle)
            x = vx * t; y = vy * t - 0.5 * g * t ** 2
            lignes += [f"Tir balistique (projectile)",
                       f"v₀ = {v0} m/s,  angle = {angle_deg}°,  t = {t} s",
                       f"vₓ = {self._fmt(vx)} m/s,  vᵧ = {self._fmt(vy)} m/s",
                       f"x(t) = {self._fmt(x)} m,  y(t) = {self._fmt(y)} m",
                       f"\n✅ Résultat : x = {self._fmt(x)} m,  y = {self._fmt(y)} m"]
        elif typ == "pendule" and len(vals) == 1:
            L = vals[0]; T = 2 * math.pi * math.sqrt(L / g)
            lignes += [f"Pendule simple",
                       f"L = {L} m,  g = {g} m/s²",
                       f"T = 2π√(L/g) = {self._fmt(T)} s",
                       f"\n✅ Résultat : T = {self._fmt(T)} s"]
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
                       f"\n✅ Résultat : P = {self._fmt(P)} N"]
        elif typ == "force" and len(vals) == 2:
            m, a = vals; F = m * a
            lignes += [f"Force (2ème loi Newton) : F = m·a = {m} × {a} = {self._fmt(F)} N",
                       f"\n✅ Résultat : F = {self._fmt(F)} N"]
        elif typ == "ec" and len(vals) == 2:
            m, v = vals; Ec = 0.5 * m * v ** 2
            lignes += [f"Énergie cinétique : Ec = ½mv² = 0.5 × {m} × {v}² = {self._fmt(Ec)} J",
                       f"\n✅ Résultat : Ec = {self._fmt(Ec)} J"]
        elif typ == "ep" and len(vals) == 2:
            m, h = vals; Ep = m * g * h
            lignes += [f"Énergie potentielle : Ep = m·g·h = {m} × {g} × {h} = {self._fmt(Ep)} J",
                       f"\n✅ Résultat : Ep = {self._fmt(Ep)} J"]
        elif typ == "travail" and len(vals) == 2:
            F, d = vals; W = F * d
            lignes += [f"Travail : W = F·d = {F} × {d} = {self._fmt(W)} J",
                       f"\n✅ Résultat : W = {self._fmt(W)} J"]
        elif typ == "puissance" and len(vals) == 2:
            W, t = vals; P = W / t if t != 0 else float('inf')
            lignes += [f"Puissance : P = W/t = {W} / {t} = {self._fmt(P)} W",
                       f"\n✅ Résultat : P = {self._fmt(P)} W"]
        elif typ == "impulsion" and len(vals) == 2:
            F, t = vals; J = F * t
            lignes += [f"Impulsion : J = F·Δt = {F} × {t} = {self._fmt(J)} N·s",
                       f"\n✅ Résultat : J = {self._fmt(J)} N·s"]
        elif typ == "elastique" and len(vals) == 2:
            k, x = vals; Ep = 0.5 * k * x ** 2
            lignes += [f"Énergie élastique : Ep = ½kx² = 0.5 × {k} × {x}² = {self._fmt(Ep)} J",
                       f"\n✅ Résultat : Ep = {self._fmt(Ep)} J"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    def physique_quantique(self, entree: str) -> str:
        tokens = entree.split()
        if len(tokens) < 2:
            return "Syntaxe : quant boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp"
        typ = tokens[1].lower()
        try:
            vals = [float(v) for v in tokens[2:]]
        except ValueError:
            return "Paramètres numériques attendus."
        h = self.CONSTANTES["h"]; hbar = self.CONSTANTES["hbar"]
        me = self.CONSTANTES["me"]; e = self.CONSTANTES["e"]
        lignes = ["PHYSIQUE QUANTIQUE", ""]
        if typ == "boite" and len(vals) == 3:
            n, m, L = int(vals[0]), vals[1], vals[2]
            if n < 1 or m <= 0 or L <= 0:
                return "n≥1, m>0, L>0."
            En = (n**2 * h**2) / (8 * m * L**2)
            lignes += [f"Particule dans une boîte 1D",
                       f"n = {n},  m = {m} kg,  L = {L} m",
                       f"Eₙ = n²h² / (8mL²) = {self._fmt(En)} J = {self._fmt(En/e)} eV",
                       f"\n✅ Résultat : E_{n} = {self._fmt(En)} J"]
        elif typ == "harmonique" and len(vals) == 3:
            n, m, omega = int(vals[0]), vals[1], vals[2]
            if n < 0 or m <= 0 or omega <= 0:
                return "n≥0, m>0, ω>0."
            En = hbar * omega * (n + 0.5)
            lignes += [f"Oscillateur harmonique quantique",
                       f"n = {n},  m = {m} kg,  ω = {omega} rad/s",
                       f"Eₙ = ħω(n + ½) = {self._fmt(En)} J = {self._fmt(En/e)} eV",
                       f"\n✅ Résultat : E_{n} = {self._fmt(En)} J"]
        elif typ == "hydrogene" and len(vals) == 1:
            n = int(vals[0])
            if n < 1:
                return "n ≥ 1."
            En = -13.6 / (n**2)
            lignes += [f"Atome d'hydrogène (Bohr)",
                       f"n = {n}",
                       f"Eₙ = -13,6 / n² = -13,6 / {n*n} = {self._fmt(En)} eV = {self._fmt(En*e)} J",
                       f"\n✅ Résultat : E_{n} = {self._fmt(En)} eV"]
        elif typ == "heisenberg" and len(vals) == 2:
            dx, dp = vals
            if dx <= 0 or dp <= 0:
                return "Δx et Δp > 0."
            produit = dx * dp
            lignes += [f"Principe d'incertitude de Heisenberg",
                       f"Δx = {dx} m,  Δp = {dp} kg·m/s",
                       f"Δx·Δp = {self._fmt(produit)},  ħ/2 = {self._fmt(hbar/2)}",
                       f"Vérification : {'✅ Respecté' if produit >= hbar/2 - 1e-30 else '❌ Non respecté'}",
                       f"\n✅ Résultat : Δx·Δp = {self._fmt(produit)} ≥ {self._fmt(hbar/2)}"]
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
            f, lam = vals; v = f * lam
            lignes += [f"Vitesse d'onde : v = f·λ = {f} × {lam} = {self._fmt(v)} m/s",
                       f"\n✅ Résultat : v = {self._fmt(v)} m/s"]
        elif typ == "doppler" and len(vals) == 3:
            f0, vs, v = vals; fobs = f0 * (v / (v + vs))
            lignes += [f"Effet Doppler : f' = f₀ · v / (v + vₛ)",
                       f"f' = {f0} × {v} / ({v} + {vs}) = {self._fmt(fobs)} Hz",
                       f"\n✅ Résultat : f' = {self._fmt(fobs)} Hz"]
        elif typ == "interference" and len(vals) == 3:
            d, lam, L = vals; y = lam * L / d
            lignes += [f"Interférence (double fente) : Δy = λL/d",
                       f"Δy = {lam} × {L} / {d} = {self._fmt(y)} m",
                       f"\n✅ Résultat : écart = {self._fmt(y)} m"]
        elif typ == "rendement" and len(vals) == 2:
            Eout, Ein = vals; rend = (Eout / Ein) * 100 if Ein != 0 else 0
            lignes += [f"Rendement : η = (E_out/E_in) × 100 = ({Eout}/{Ein}) × 100 = {self._fmt(rend)} %",
                       f"\n✅ Résultat : η = {self._fmt(rend)} %"]
        elif typ == "thermique" and len(vals) == 3:
            m, c, dt = vals; Q = m * c * dt
            lignes += [f"Énergie thermique : Q = m·c·ΔT = {m} × {c} × {dt} = {self._fmt(Q)} J",
                       f"\n✅ Résultat : Q = {self._fmt(Q)} J"]
        elif typ == "electrique" and len(vals) == 3:
            U, I, t = vals; E = U * I * t; P = U * I
            lignes += [f"Énergie électrique : E = U·I·t = {U} × {I} × {t} = {self._fmt(E)} J",
                       f"Puissance : P = U·I = {self._fmt(P)} W",
                       f"\n✅ Résultat : E = {self._fmt(E)} J,  P = {self._fmt(P)} W"]
        elif typ == "resistance" and len(vals) == 3:
            R, I, t = vals; E = R * I**2 * t
            lignes += [f"Effet Joule : E = R·I²·t = {R} × {I}² × {t} = {self._fmt(E)} J",
                       f"\n✅ Résultat : E = {self._fmt(E)} J"]
        else:
            return "Type ou paramètres invalides."
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, lignes[-1] if lignes else "")
        return texte

    # ------------------------------------------------------------------
    # Conversion d'unités
    # ------------------------------------------------------------------
    def convertir_unites(self, entree: str) -> str:
        m = re.search(r"convertir\s+([\d\.]+)\s*(\w+)\s+en\s*(\w+)", entree, re.IGNORECASE)
        if not m:
            return "Syntaxe : convertir 100 cm en m"
        valeur = float(m.group(1)); src = m.group(2).lower(); dst = m.group(3).lower()
        toutes: Dict[str, Tuple[str, float]] = {}
        toutes.update({k:("longueur",v) for k,v in self.UNITES_LONGUEUR.items()})
        toutes.update({k:("masse",v) for k,v in self.UNITES_MASSE.items()})
        toutes.update({k:("temps",v) for k,v in self.UNITES_TEMPS.items()})
        if src not in toutes or dst not in toutes:
            return "Unité non reconnue."
        ts, fs = toutes[src]; td, fd = toutes[dst]
        if ts != td:
            return f"Impossible {src} ({ts}) → {dst} ({td})."
        resultat = valeur * fs / fd
        lignes = [f"Conversion ({ts}) :", f"  {valeur} {src} → ? {dst}", "",
                  f"= {valeur} × {fs} / {fd} = {self._fmt(resultat)}",
                  f"\n✅ Résultat : {valeur} {src} = {self._fmt(resultat)} {dst}"]
        texte = "\n".join(lignes)
        self._enregistrer(entree, texte, f"{valeur} {src} = {resultat} {dst}")
        return texte

    def constante_physique(self, entree: str) -> str:
        return self.bibliotheque_reference(entree)

    def _extraire(self, entree: str, mots_cles: set) -> Optional[str]:
        basse = entree.lower()
        start = None
        for mc in mots_cles:
            idx = basse.find(mc.lower())
            if idx != -1:
                start = idx + len(mc); break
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
# INTERFACE MODERNE (enfants + adultes, simple et avancé)
# ===========================================================================
class MathCalcApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MathCalc | Calcul scientifique & physique")
        self.root.geometry("1250x820")
        self.root.minsize(1000, 700)
        self.root.configure(bg=C["bg"])
        try:
            self.root.iconbitmap("mathcalc.ico")
        except tk.TclError:
            pass

        self.moteur = MoteurCalcul()
        self.nlp = InterpreteurNaturel(self.moteur)
        self._setup_styles()
        self._construire_interface()
        self._verifier_dependances()

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TNotebook", background=C["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=C["surface"], foreground=C["text_m"],
                        padding=[17, 11], font=("Segoe UI", 10, "bold"),
                        borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", C["primary"])],
                  foreground=[("selected", "#ffffff")],
                  padding=[("selected", [19, 12])])
        style.configure("TEntry", padding=9, fieldbackground="#ffffff",
                        foreground=C["text"], bordercolor=C["border"])

    def _construire_interface(self):
        # En-tête
        header = tk.Frame(self.root, bg="#17233e", height=78)
        header.pack(fill=tk.X); header.pack_propagate(False)
        tk.Label(header, text="🧮 MathCalc", font=("Segoe UI", 22, "bold"),
                 bg="#17233e", fg="#ffffff").pack(side=tk.LEFT, padx=24, pady=13)
        tk.Label(header, text="Calculatrice Scientifique • Mathématiques • Physique • Statistiques",
                 font=("Segoe UI", 10), bg="#17233e", fg="#c7d2fe").pack(side=tk.LEFT, padx=(0,20), pady=12)
        tk.Frame(self.root, bg=C["secondary"], height=3).pack(fill=tk.X)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=18, pady=14)
        self.root.bind("<Control-Return>", lambda _event: self.executer_nlp())

        # L'assistant est le point d'entrée par défaut : l'utilisateur formule
        # son besoin, l'interpréteur sélectionne le moteur adapté.
        self._onglet_langage_naturel()
        self._onglet_calcul_simple()
        self._onglet_calculatrice()
        self._onglet_trigonometrie()
        self._onglet_graphique()
        self._onglet_statistiques()
        self._onglet_maths_avancees()
        self._onglet_physique()
        self._onglet_outils()
        self._onglet_historique()

        self.status = tk.Label(self.root, text="Prêt", bg=C["surface"], fg=C["text_m"],
                               anchor=tk.W, font=("Segoe UI", 9), padx=10, pady=4)
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

    # ---------- Accueil ----------
    def _onglet_accueil(self):
        frame = tk.Frame(self.notebook, bg=C["bg"])
        self.notebook.add(frame, text="🏠  Accueil")
        card = tk.Frame(frame, bg=C["surface"], bd=0, relief=tk.FLAT)
        card.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        tk.Label(card, text="Bienvenue sur MathCalc !",
                 font=("Segoe UI", 16, "bold"), bg=C["surface"], fg=C["text"]).pack(anchor=tk.W, padx=25, pady=(25,5))
        tk.Label(card, text="Une calculatrice complète, rapide et facile d'utilisation pour tous les âges.",
                 font=("Segoe UI", 11), bg=C["surface"], fg=C["text_m"]).pack(anchor=tk.W, padx=25, pady=(0,15))
        features = [
            ("🧮 Calcul simple", "Addition, soustraction, multiplication, division avec boutons"),
            ("🔬 Calculatrice", "Équations 1er/2nd degré, dérivées, intégrales"),
            ("📈 Graphiques", "Tracé de fonctions f(x) en 2D"),
            ("📊 Statistiques", "Moyenne, variance, régression, lois de probabilité"),
            ("🔢 Maths avancées", "Matrices n×n, systèmes à n-inconnues"),
            ("⚛️ Physique", "Cinématique, dynamique, quantique, ondes, énergie"),
            ("🔧 Outils", "Conversion d'unités, constantes physiques"),
        ]
        for title, desc in features:
            row = tk.Frame(card, bg=C["surface"])
            row.pack(fill=tk.X, padx=25, pady=5)
            tk.Label(row, text=title, font=("Segoe UI", 11, "bold"),
                     bg=C["surface"], fg=C["primary"], width=24, anchor=tk.W).pack(side=tk.LEFT)
            tk.Label(row, text=desc, font=("Segoe UI", 10),
                     bg=C["surface"], fg=C["text_m"], anchor=tk.W).pack(side=tk.LEFT)

    # ---------- Helper ----------
    def _creer_onglet(self, nom: str, icon: str = "") -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=C["bg"])
        self.notebook.add(frame, text=f"{icon}  {nom}")
        return frame

    def _ajouter_saisie(self, parent, label: str, placeholder: str = "") -> ttk.Entry:
        tk.Label(parent, text=label, font=("Segoe UI", 10, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor=tk.W, padx=10, pady=(8,2))
        ent = ttk.Entry(parent, font=("Consolas", 11), width=80)
        ent.pack(fill=tk.X, padx=10, pady=(0,8))
        if placeholder:
            ent.insert(0, placeholder)
        return ent

    def _ajouter_resultat(self, parent) -> scrolledtext.ScrolledText:
        tk.Label(parent, text="Résultat détaillé", font=("Segoe UI", 10, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor=tk.W, padx=10, pady=(8,2))
        txt = scrolledtext.ScrolledText(parent, wrap=tk.WORD, font=("Consolas", 11),
                                        height=14, bg=C["surface"], relief=tk.FLAT, bd=1,
                                        highlightbackground=C["border"], highlightthickness=1)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0,10))
        return txt

    def _ajouter_bouton(self, parent, text: str, command, icon: str = "",
                        bg: str = C["primary"], width: int = 170) -> tk.Canvas:
        btn = tk.Canvas(parent, width=width, height=42, highlightthickness=0, bd=0, bg=C["bg"])
        def draw(hover=False):
            btn.delete("all")
            col = C["primary_d"] if (hover and bg==C["primary"]) else bg
            r = 12
            x0,y0,x1,y1 = 2,2,width-2,40
            btn.create_round_rect = lambda *a, **k: btn.create_polygon(*a, smooth=True, **k)
            pts = [x0+r,y0, x1-r,y0, x1,y0, x1,y0+r, x1,y1-r, x1,y1, x1-r,y1, x0+r,y1, x0,y1, x0,y1-r, x0,y0+r, x0,y0]
            btn.create_polygon(pts, smooth=True, fill=col, outline="")
            lbl = f"{icon}  {text}" if icon else text
            btn.create_text(width//2, 21, text=lbl, fill="#ffffff",
                            font=("Segoe UI", 10, "bold"))
        draw()
        btn.bind("<Enter>", lambda e: (draw(True), btn.config(cursor="hand2")))
        btn.bind("<Leave>", lambda e: draw(False))
        btn.bind("<Button-1>", lambda e: draw(True))
        btn.bind("<ButtonRelease-1>", lambda e: (draw(False), command() if command else None))
        btn.pack(pady=7)
        return btn

    def _remplir(self, widget: ttk.Entry, valeur: str):
        widget.delete(0, tk.END); widget.insert(0, valeur)

    # ---------- Calcul simple (boutons cliquables - enfants) ----------
    def _onglet_calcul_simple(self):
        frame = self._creer_onglet("Calcul Simple", "🧮")

        # Écran
        tk.Label(frame, text="Résultat :", font=("Segoe UI", 11, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor=tk.W, padx=10, pady=(10,2))
        self.ecran_simple = tk.Entry(frame, font=("Consolas", 20), justify=tk.RIGHT,
                                     bg=C["surface"], relief=tk.FLAT, bd=1,
                                     highlightbackground=C["border"], highlightthickness=2)
        self.ecran_simple.pack(fill=tk.X, padx=10, pady=(0,10))
        self.ecran_simple.insert(0, "0")

        # Clavier
        kb = tk.Frame(frame, bg=C["bg"]); kb.pack(padx=10, pady=10)
        boutons = [
            ["7","8","9","÷"],
            ["4","5","6","×"],
            ["1","2","3","-"],
            ["0",".","=","+"],
            ["C","⌫","²","√"],
        ]
        colors = {"÷":C["secondary"],"×":C["secondary"],"-":C["secondary"],"+":C["secondary"],
                  "=":C["accent"],"C":C["danger"],"⌫":C["warn"],"²":C["warn"],"√":C["warn"]}
        for ligne in boutons:
            lr = tk.Frame(kb, bg=C["bg"]); lr.pack(pady=3)
            for b in ligne:
                col = colors.get(b, C["surface"])
                fg = "#ffffff" if b in colors else C["text"]
                bt = tk.Button(lr, text=b, font=("Segoe UI", 14, "bold"), width=5, height=2,
                               bg=col, fg=fg, relief=tk.FLAT, cursor="hand2",
                               command=lambda val=b: self._clic_simple(val))
                bt.pack(side=tk.LEFT, padx=4)

        self.resultat_simple = self._ajouter_resultat(frame)

    def _clic_simple(self, val: str):
        actuel = self.ecran_simple.get()
        if val == "C":
            self.ecran_simple.delete(0, tk.END); self.ecran_simple.insert(0, "0")
        elif val == "⌫":
            self.ecran_simple.delete(0, tk.END); self.ecran_simple.insert(0, actuel[:-1] or "0")
        elif val == "=":
            try:
                expr = actuel.replace("×","*").replace("÷","/")
                r = eval(expr, {"__builtins__":{}}, {"__builtins__":{}})
                self.ecran_simple.delete(0, tk.END); self.ecran_simple.insert(0, str(r))
                self.resultat_simple.delete("1.0", tk.END)
                self.resultat_simple.insert(tk.END, f"{actuel} = {self.moteur._fmt(r)}")
            except Exception as exc:
                self.resultat_simple.delete("1.0", tk.END)
                self.resultat_simple.insert(tk.END, f"Erreur : {exc}")
        elif val == "²":
            try:
                r = float(actuel)**2
                self.ecran_simple.delete(0, tk.END); self.ecran_simple.insert(0, str(r))
            except Exception:
                pass
        elif val == "√":
            try:
                r = math.sqrt(float(actuel))
                self.ecran_simple.delete(0, tk.END); self.ecran_simple.insert(0, str(r))
            except Exception:
                pass
        else:
            if actuel == "0":
                self.ecran_simple.delete(0, tk.END)
            self.ecran_simple.insert(tk.END, val)

    # ---------- Calculatrice (texte) ----------
    def _onglet_calculatrice(self):
        frame = self._creer_onglet("Calculatrice", "🔬")
        self.entree_calc = self._ajouter_saisie(frame, "Entrez votre calcul ou équation :",
                                                "Ex: 2x + 5 = 15  ou  x^2 - 5x + 6 = 0")
        self.entree_calc.bind("<Return>", lambda e: self.executer_calculatrice())
        bf = tk.Frame(frame, bg=C["bg"]); bf.pack(fill=tk.X, padx=10, pady=6)
        self._ajouter_bouton(bf, "Calculer", self.executer_calculatrice, "▶", width=150)
        self._ajouter_bouton(bf, "Effacer", lambda: self.entree_calc.delete(0, tk.END), "🗑",
                             bg=C["danger"], width=150)

        ex = tk.LabelFrame(frame, text="Exemples rapides", bg=C["bg"],
                           fg=C["text"], font=("Segoe UI", 10, "bold"))
        ex.pack(fill=tk.X, padx=10, pady=8)
        exemples = [
            ("2x + 5 = 15", "2x + 5 = 15"),
            ("x² - 5x + 6 = 0", "x^2 - 5x + 6 = 0"),
            ("dérivée", "derivee(x^2 + 3x + 2)"),
            ("intégrale", "integrale(x^2, 0, 2)"),
            ("sin(30)", "sin(30)"),
            ("système", "systeme 2x + 3y = 8 ; x - y = 1"),
        ]
        for lt, v in exemples:
            bt = tk.Button(ex, text=f"{lt}\n{v}", command=lambda val=v: self._remplir(self.entree_calc, val),
                           bg=C["surface"], fg=C["text"], font=("Segoe UI", 9),
                           relief=tk.FLAT, bd=1, highlightbackground=C["border"],
                           highlightthickness=1, cursor="hand2", width=16, height=3, justify=tk.LEFT)
            bt.pack(side=tk.LEFT, padx=4, pady=4)

        self.resultat_calc = self._ajouter_resultat(frame)

    def executer_calculatrice(self):
        entree = self.entree_calc.get().strip()
        if not entree:
            return
        try:
            # 1. Tentative d'interprétation en langage naturel
            domaine, commande, params = self.nlp.interpreter(entree)
            if domaine is not None and commande is not None:
                texte = self.nlp.executer(domaine, commande, params)
                domaines_noms = {
                    "calcul": "🧮 Calcul",
                    "equation": "📐 Équation",
                    "derivee": "∂ Dérivée",
                    "integrale": "∫ Intégrale",
                    "stats": "📊 Statistiques",
                    "regression": "📉 Régression",
                    "binom": "🎲 Binomiale",
                    "normale": "🔔 Normale",
                    "cinema": "🎬 Cinématique",
                    "dyn": "⚡ Dynamique",
                    "quant": "⚛️ Quantique",
                    "onde": "🌊 Ondes/Énergie",
                    "matrice": "🔷 Matrice",
                    "conversion": "📏 Conversion",
                    "constante": "⚛️ Constante",
                    "graphique": "📈 Graphique",
                }
                texte = f"[{domaines_noms.get(domaine, domaine)}]\n{texte}"
            else:
                # 2. Fallback : exécution directe (syntaxe technique)
                if "=" in entree and not entree.lower().startswith("convertir"):
                    texte = self.moteur.resoudre_equation(entree)
                elif any(m in entree.lower() for m in {"derivee","dérivée","deriver","d/dx"}):
                    texte = self.moteur.calculer_derivee(entree)
                elif any(m in entree.lower() for m in {"integrale","intégrale","∫"}):
                    texte = self.moteur.calculer_integrale(entree)
                elif entree.lower().startswith("convertir"):
                    texte = self.moteur.convertir_unites(entree)
                elif entree.lower().startswith("constante"):
                    texte = self.moteur.constante_physique(entree)
                else:
                    expr, val = self.moteur.evaluer_expression(entree)
                    texte = f"{expr} = {self.moteur._fmt(val) if val is not None else val}"
        except Exception as exc:
            texte = f"Erreur : {exc}"
        self.resultat_calc.delete("1.0", tk.END)
        self.resultat_calc.insert(tk.END, texte)
        self.status.config(text="Calcul terminé")

    def _onglet_trigonometrie(self):
        frame = self._creer_onglet("Trigonométrie", "∿")
        intro = tk.Frame(frame, bg=C["surface"], highlightbackground=C["border"],
                         highlightthickness=1)
        intro.pack(fill=tk.X, padx=18, pady=(16, 8))
        tk.Label(intro, text="Trigonométrie avancée", font=("Segoe UI", 16, "bold"),
                 bg=C["surface"], fg=C["text"]).pack(anchor=tk.W, padx=16, pady=(12, 3))
        tk.Label(intro, text="Angles en degrés pour les évaluations numériques ; équations symboliques en radians.",
                 font=("Segoe UI", 10), bg=C["surface"], fg=C["text_m"]).pack(
                     anchor=tk.W, padx=16, pady=(0, 12))
        self.entree_trigo = self._ajouter_saisie(
            frame, "Expression, identité ou équation :", "Ex. simplifie sin(x)^2 + cos(x)^2"
        )
        self.entree_trigo.bind("<Return>", lambda _event: self.executer_trigonometrie())
        row = tk.Frame(frame, bg=C["bg"])
        row.pack(fill=tk.X, padx=10)
        self._ajouter_bouton(row, "Analyser", self.executer_trigonometrie, "∿", width=150)
        examples = tk.LabelFrame(frame, text="Exemples", bg=C["bg"], fg=C["text"],
                                 font=("Segoe UI", 10, "bold"))
        examples.pack(fill=tk.X, padx=12, pady=6)
        for label, query in (
            ("Identité fondamentale", "simplifie sin(x)^2 + cos(x)^2"),
            ("Équation périodique", "résous sin(x) = 1/2"),
            ("Valeur exacte", "cos(60°)"),
            ("Double angle", "développe sin(2*x)"),
            ("Degrés → radians", "convertir 180 degrés en radians"),
        ):
            tk.Button(
                examples, text=label, command=lambda q=query: self._lancer_trigo(q),
                font=("Segoe UI", 9), bg=C["surface"], fg=C["text"], relief=tk.FLAT,
                padx=10, pady=7, cursor="hand2", highlightbackground=C["border"],
                highlightthickness=1,
            ).pack(side=tk.LEFT, padx=4, pady=5)
        self.resultat_trigo = self._ajouter_resultat(frame)

    def _lancer_trigo(self, query: str):
        self._remplir(self.entree_trigo, query)
        self.executer_trigonometrie()

    def executer_trigonometrie(self):
        result = self.moteur.trigonometrie(self.entree_trigo.get())
        self.resultat_trigo.delete("1.0", tk.END)
        self.resultat_trigo.insert(tk.END, result)

    # ---------- Graphique ----------
    def _onglet_graphique(self):
        frame = self._creer_onglet("Graphiques", "📈")
        if not HAS_MATPLOTLIB:
            tk.Label(frame, text="matplotlib n'est pas installé.\npip install matplotlib",
                     fg=C["danger"], bg=C["bg"], font=("Segoe UI", 12)).pack(expand=True)
            return
        ctrl = tk.Frame(frame, bg=C["bg"]); ctrl.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(ctrl, text="f(x) = ", bg=C["bg"], fg=C["text"], font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.entree_fx = ttk.Entry(ctrl, width=30, font=("Consolas", 11)); self.entree_fx.insert(0,"x**2")
        self.entree_fx.pack(side=tk.LEFT, padx=6)
        tk.Label(ctrl, text="x min :", bg=C["bg"], fg=C["text"]).pack(side=tk.LEFT, padx=(12,0))
        self.entree_xmin = ttk.Entry(ctrl, width=6, font=("Consolas", 11)); self.entree_xmin.insert(0,"-10")
        self.entree_xmin.pack(side=tk.LEFT)
        tk.Label(ctrl, text="x max :", bg=C["bg"], fg=C["text"]).pack(side=tk.LEFT, padx=(12,0))
        self.entree_xmax = ttk.Entry(ctrl, width=6, font=("Consolas", 11)); self.entree_xmax.insert(0,"10")
        self.entree_xmax.pack(side=tk.LEFT)
        self._ajouter_bouton(ctrl, "Tracer", self.tracer_fonction, "📊", width=120)
        self._ajouter_bouton(ctrl, "Effacer", self.effacer_graphique, "🗑", bg=C["danger"], width=120)

        self.fig = Figure(figsize=(8,5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        ex = tk.LabelFrame(frame, text="Exemples", bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        ex.pack(fill=tk.X, padx=10, pady=4)
        for lt, v in [("x²","x**2"),("sin(x)","sin(x)"),("exp(-x²)","exp(-x**2)"),("1/x","1/x")]:
            bt = tk.Button(ex, text=lt, command=lambda val=v: self._remplir(self.entree_fx, val),
                           bg=C["surface"], fg=C["text"], font=("Segoe UI", 10),
                           relief=tk.FLAT, bd=1, highlightbackground=C["border"],
                           highlightthickness=1, cursor="hand2", width=12)
            bt.pack(side=tk.LEFT, padx=4, pady=4)

    def tracer_fonction(self):
        if not HAS_MATPLOTLIB:
            return
        expr_str = self.entree_fx.get().strip()
        try:
            xmin = float(self.entree_xmin.get()); xmax = float(self.entree_xmax.get())
        except ValueError:
            messagebox.showerror("Erreur", "Bornes invalides."); return
        if xmin >= xmax:
            messagebox.showerror("Erreur", "x min < x max requis."); return
        try:
            x = np.linspace(xmin, xmax, 1000)
            ctx = {"x":x,"np":np,"sin":np.sin,"cos":np.cos,"tan":np.tan,
                   "exp":np.exp,"log":np.log,"sqrt":np.sqrt,"pi":np.pi,"e":np.e,"abs":np.abs}
            y = eval(expr_str, {"__builtins__":{}}, ctx)
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible de tracer : {exc}"); return
        self.ax.clear()
        self.ax.plot(x, y, linewidth=2.5, color=C["primary"])
        self.ax.axhline(0, color="black", linewidth=0.8); self.ax.axvline(0, color="black", linewidth=0.8)
        self.ax.set_title(f"f(x) = {expr_str}", fontsize=12, fontweight="bold")
        self.ax.set_xlabel("x"); self.ax.set_ylabel("f(x)"); self.ax.grid(True, alpha=0.3)
        self.canvas.draw(); self.status.config(text="Graphique tracé")

    def effacer_graphique(self):
        if HAS_MATPLOTLIB:
            self.ax.clear(); self.ax.grid(True, alpha=0.3); self.canvas.draw()

    # ---------- Statistiques ----------
    def _onglet_statistiques(self):
        frame = self._creer_onglet("Statistiques", "📊")
        intro = tk.Label(frame, text="Descriptif complet : dispersion, quartiles, asymétrie, valeurs atypiques et IC 95 % approximatif.",
                         bg=C["bg"], fg=C["text_m"], font=("Segoe UI", 10))
        intro.pack(anchor=tk.W, padx=12, pady=(10, 2))
        self.entree_stats = self._ajouter_saisie(frame, "Échantillon (séparé par espaces ou points-virgules) :",
                                                 "Ex: 1 2 3 4 5 6 7 8 9 10")
        self._ajouter_bouton(frame, "Analyse statistique complète", self.executer_statistiques, "📊",
                             width=220)
        self.entree_reg = self._ajouter_saisie(frame, "Régression (x,y ; x,y ; ...) :", "Ex: 1,2 ; 2,4 ; 3,6")
        self._ajouter_bouton(frame, "Régression", self.executer_regression, "📉")
        fr = tk.Frame(frame, bg=C["bg"]); fr.pack(fill=tk.X, padx=10, pady=6)
        self.entree_binom = self._ajouter_saisie(
            fr, "Binomiale (n, p, k ; accepte aussi « au plus/au moins/entre ») :",
            "Ex: n=10 p=0.5 au plus 3"
        )
        self.entree_binom.pack(fill=tk.X, padx=10, pady=(0,8))
        self._ajouter_bouton(fr, "Probabilité binomiale", self.executer_binomiale, "🎲",
                             width=210)
        self.entree_poisson = self._ajouter_saisie(
            fr, "Poisson (λ, k ; exact, au plus ou au moins) :",
            "Ex: Poisson λ=3 au plus 2"
        )
        self.entree_poisson.pack(fill=tk.X, padx=10, pady=(0,8))
        self._ajouter_bouton(fr, "Probabilité de Poisson", self.executer_poisson, "λ",
                             width=210)
        self.entree_hyper = self._ajouter_saisie(
            fr, "Hypergéométrique (N, K, n, k — sans remise) :",
            "Ex: 50 5 10 au plus 2"
        )
        self.entree_hyper.pack(fill=tk.X, padx=10, pady=(0,8))
        self._ajouter_bouton(fr, "Probabilité hypergéométrique", self.executer_hypergeometrique,
                             "🎯", width=250)
        self.entree_bayes = self._ajouter_saisie(
            fr, "Bayes (prévalence, sensibilité, spécificité, proportions 0–1) :",
            "Ex: Bayes 0.01 0.99 0.95"
        )
        self.entree_bayes.pack(fill=tk.X, padx=10, pady=(0,8))
        self._ajouter_bouton(fr, "Calcul de Bayes", self.executer_bayes, "P",
                             width=170)
        self.entree_norm = self._ajouter_saisie(
            fr, "Normale : (x μ σ), (entre a b μ σ), ou (quantile p μ σ) :",
            "Ex: entre -1 1 0 1"
        )
        self.entree_norm.pack(fill=tk.X, padx=10, pady=(0,8))
        self._ajouter_bouton(fr, "Probabilité normale", self.executer_normale, "🔔",
                             width=210)
        self.resultat_stats = self._ajouter_resultat(frame)

    def executer_statistiques(self):
        t = self.moteur.statistiques(self.entree_stats.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_regression(self):
        t = self.moteur.regression_lineaire(self.entree_reg.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_binomiale(self):
        t = self.moteur.probabilite_binomial(self.entree_binom.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_poisson(self):
        t = self.moteur.probabilite_poisson(self.entree_poisson.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_hypergeometrique(self):
        t = self.moteur.probabilite_hypergeometrique(self.entree_hyper.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_bayes(self):
        t = self.moteur.probabilite_bayes(self.entree_bayes.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)
    def executer_normale(self):
        t = self.moteur.probabilite_normale(self.entree_norm.get())
        self.resultat_stats.delete("1.0", tk.END); self.resultat_stats.insert(tk.END, t)

    # ---------- Maths avancées ----------
    def _onglet_maths_avancees(self):
        frame = self._creer_onglet("Maths Avancées", "🔢")
        fr1 = tk.LabelFrame(frame, text="Système d'équations linéaires (n×n)",
                            bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        fr1.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(fr1, text="Équations séparées par ' ; ' :", bg=C["bg"], fg=C["text_m"]).pack(anchor=tk.W, padx=8, pady=2)
        self.entree_systeme = ttk.Entry(fr1, width=100, font=("Consolas", 11))
        self.entree_systeme.insert(0, "2x + 3y = 8 ; x - y = 1")
        self.entree_systeme.pack(fill=tk.X, padx=8, pady=4)
        self._ajouter_bouton(fr1, "Résoudre le système", self.executer_systeme, "🔢", width=190)

        fr2 = tk.LabelFrame(frame, text="Matrice [[a,b],[c,d]]",
                            bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        fr2.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(fr2, text="Ex: matrice [[1,2],[3,4]].inv()  |  .det()  |  .rang()  |  .prop()  |  .trace()",
                 bg=C["bg"], fg=C["text_m"]).pack(anchor=tk.W, padx=8, pady=2)
        self.entree_mat = ttk.Entry(fr2, width=100, font=("Consolas", 11))
        self.entree_mat.insert(0, "matrice [[1,2],[3,4]].inv()")
        self.entree_mat.pack(fill=tk.X, padx=8, pady=4)
        self._ajouter_bouton(fr2, "Calculer", self.executer_matrice, "🔷", width=190)
        self.resultat_maths = self._ajouter_resultat(frame)

    def executer_systeme(self):
        t = self.moteur.resoudre_systeme_n(self.entree_systeme.get())
        self.resultat_maths.delete("1.0", tk.END); self.resultat_maths.insert(tk.END, t)
    def executer_matrice(self):
        e = self.entree_mat.get()
        if any(a in e.lower() for a in {".det",".inv",".rang",".prop",".trace","déterminant","inverse","propres"}):
            t = self.moteur.analyse_matrice(e)
        else:
            t = self.moteur.operation_matrice_avancee(e)
        self.resultat_maths.delete("1.0", tk.END); self.resultat_maths.insert(tk.END, t)

    # ---------- Physique ----------
    def _onglet_physique(self):
        frame = self._creer_onglet("Physique", "⚛️")
        fr1 = tk.LabelFrame(frame, text="Cinématique et Dynamique",
                            bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        fr1.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr1, text="cinema mru x0 v t  |  mrua x0 v0 a t  |  proj v0 angle t  |  pendule L",
                 bg=C["bg"], fg=C["text_m"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        tk.Label(fr1, text="dyn poids m  |  force m a  |  ec m v  |  ep m h  |  travail F d  |  puissance W t  |  impulsion F t  |  elastique k x",
                 bg=C["bg"], fg=C["text_m"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_dyn = ttk.Entry(fr1, width=110, font=("Consolas", 11))
        self.entree_dyn.insert(0, "dyn ec 2 3")
        self.entree_dyn.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr1, "Calculer", self.executer_dynamique, "⚡", width=190)

        fr2 = tk.LabelFrame(frame, text="Physique Quantique",
                            bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        fr2.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr2, text="quant boite n m L  |  harmonique n m omega  |  hydrogene n  |  heisenberg dx dp",
                 bg=C["bg"], fg=C["text_m"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_quant = ttk.Entry(fr2, width=110, font=("Consolas", 11))
        self.entree_quant.insert(0, "quant boite 1 9.11e-31 1e-10")
        self.entree_quant.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr2, "Calculer", self.executer_quantique, "⚛️", width=190)

        fr3 = tk.LabelFrame(frame, text="Ondes et Énergie",
                            bg=C["bg"], fg=C["text"], font=("Segoe UI", 10, "bold"))
        fr3.pack(fill=tk.X, padx=10, pady=6)
        tk.Label(fr3, text="onde vitesse f lambda  |  doppler f0 vs v  |  energie rendement Eout Ein",
                 bg=C["bg"], fg=C["text_m"], font=("Consolas", 9)).pack(anchor=tk.W, padx=6, pady=1)
        self.entree_onde = ttk.Entry(fr3, width=110, font=("Consolas", 11))
        self.entree_onde.insert(0, "energie rendement 80 100")
        self.entree_onde.pack(fill=tk.X, padx=6, pady=4)
        self._ajouter_bouton(fr3, "Calculer", self.executer_onde, "⚡", width=190)
        self.resultat_physique = self._ajouter_resultat(frame)

    def executer_dynamique(self):
        e = self.entree_dyn.get()
        t = self.moteur.physique_cinematique(e) if e.split()[0].lower()=="cinema" else self.moteur.physique_dynamique(e)
        self.resultat_physique.delete("1.0", tk.END); self.resultat_physique.insert(tk.END, t)
    def executer_quantique(self):
        t = self.moteur.physique_quantique(self.entree_quant.get())
        self.resultat_physique.delete("1.0", tk.END); self.resultat_physique.insert(tk.END, t)
    def executer_onde(self):
        t = self.moteur.physique_ondes_energie(self.entree_onde.get())
        self.resultat_physique.delete("1.0", tk.END); self.resultat_physique.insert(tk.END, t)

    # ---------- Outils ----------
    def _onglet_outils(self):
        frame = self._creer_onglet("Outils", "🔧")
        self.entree_conv = self._ajouter_saisie(frame, "Conversion d'unités :", "Ex: convertir 100 cm en m")
        self._ajouter_bouton(frame, "Convertir", self.executer_conversion, "📏")
        self.entree_const = self._ajouter_saisie(frame, "Constante physique :", "Ex: constante c")
        self._ajouter_bouton(frame, "Afficher", self.executer_constante, "⚛️")
        self.resultat_outils = self._ajouter_resultat(frame)

    def executer_conversion(self):
        t = self.moteur.convertir_unites(self.entree_conv.get())
        self.resultat_outils.delete("1.0", tk.END); self.resultat_outils.insert(tk.END, t)
    def executer_constante(self):
        t = self.moteur.constante_physique(self.entree_const.get())
        self.resultat_outils.delete("1.0", tk.END); self.resultat_outils.insert(tk.END, t)

    # ---------- Langage Naturel ----------
    def _onglet_langage_naturel(self):
        frame = self._creer_onglet("Assistant", "M")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        hero = tk.Frame(frame, bg=C["bg"])
        hero.grid(row=0, column=0, sticky="ew", padx=34, pady=(30, 14))
        tk.Label(hero, text="Assistant scientifique", font=("Segoe UI", 23, "bold"),
                 bg=C["bg"], fg=C["text"]).pack(anchor=tk.W)
        tk.Label(hero, text="Décrivez votre problème. MathCalc choisit automatiquement l’outil adapté.",
                 font=("Segoe UI", 11), bg=C["bg"], fg=C["text_m"]).pack(anchor=tk.W, pady=(4, 0))

        composer = tk.Frame(frame, bg=C["surface"], highlightbackground=C["border"],
                            highlightthickness=1)
        composer.grid(row=1, column=0, sticky="ew", padx=34, pady=(0, 14))
        composer.columnconfigure(0, weight=1)
        tk.Label(composer, text="VOTRE QUESTION", font=("Segoe UI", 9, "bold"),
                 bg=C["surface"], fg=C["text_m"]).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))
        self.entree_nlp = ttk.Entry(composer, font=("Segoe UI", 14))
        self.entree_nlp.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12), ipady=8)
        self.entree_nlp.bind("<Return>", lambda e: self.executer_nlp())

        actions = tk.Frame(composer, bg=C["surface"])
        actions.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 10))
        tk.Button(actions, text="Résoudre  →", command=self.executer_nlp,
                  font=("Segoe UI", 10, "bold"), bg=C["primary"], fg="white",
                  activebackground=C["primary_d"], activeforeground="white",
                  relief=tk.FLAT, padx=18, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=4)
        tk.Button(actions, text="Effacer", command=lambda: self.entree_nlp.delete(0, tk.END),
                  font=("Segoe UI", 10), bg=C["surface"], fg=C["text_m"],
                  relief=tk.FLAT, padx=12, pady=8, cursor="hand2").pack(side=tk.LEFT)

        content = tk.Frame(frame, bg=C["bg"])
        content.grid(row=2, column=0, sticky="nsew", padx=34, pady=(0, 24))
        content.columnconfigure(0, weight=1)
        content.rowconfigure(2, weight=1)
        tk.Label(content, text="EXEMPLES — cliquez pour lancer une résolution",
                 font=("Segoe UI", 9, "bold"),
                 bg=C["bg"], fg=C["text_m"]).grid(row=0, column=0, sticky="w", pady=(0, 8))
        examples = tk.Frame(content, bg=C["bg"])
        examples.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        for question in ("Résous 2x + 5 = 15", "Dérivée de x^2 + 3x",
                         "Moyenne de 1 2 3 4 5", "Masse 2 kg, vitesse 3 m/s : énergie cinétique ?",
                         "Distance à 10 m/s pendant 5 s ?"):
            tk.Button(examples, text=question,
                      command=lambda q=question: self._soumettre_exemple(q),
                      font=("Segoe UI", 9), bg=C["surface"], fg=C["text"],
                      relief=tk.FLAT, padx=10, pady=7, cursor="hand2",
                      highlightbackground=C["border"], highlightthickness=1).pack(
                          side=tk.LEFT, padx=(0, 7), pady=2)
        result_card = tk.Frame(content, bg=C["surface"], highlightbackground=C["border"],
                               highlightthickness=1)
        result_card.grid(row=2, column=0, sticky="nsew")
        result_card.rowconfigure(1, weight=1)
        result_card.columnconfigure(0, weight=1)
        result_header = tk.Frame(result_card, bg=C["surface"])
        result_header.grid(row=0, column=0, sticky="ew", padx=14, pady=9)
        result_header.columnconfigure(0, weight=1)
        tk.Label(result_header, text="CONVERSATION DE RÉSOLUTION",
                 font=("Segoe UI", 9, "bold"), bg=C["surface"],
                 fg=C["text_m"]).grid(row=0, column=0, sticky="w")
        tk.Button(result_header, text="Effacer la conversation",
                  command=self.effacer_conversation, font=("Segoe UI", 9),
                  bg=C["surface"], fg=C["primary"], relief=tk.FLAT,
                  cursor="hand2").grid(row=0, column=1, sticky="e")
        self.resultat_nlp = scrolledtext.ScrolledText(
            result_card, wrap=tk.WORD, font=("Segoe UI", 11), height=12,
            bg=C["surface"], fg=C["text"], relief=tk.FLAT, bd=0,
            padx=18, pady=12, state=tk.DISABLED)
        self.resultat_nlp.grid(row=1, column=0, sticky="nsew")
        self.resultat_nlp.tag_configure("question", foreground=C["primary"],
                                        font=("Segoe UI", 10, "bold"), spacing1=5)
        self.resultat_nlp.tag_configure("answer", foreground=C["text"],
                                        font=("Segoe UI", 11), spacing3=8)
        self.resultat_nlp.tag_configure("divider", foreground=C["border"])
        self.conversation_count = 0
        self._ajouter_message_assistant(
            "MathCalc est prêt. Posez une question ou choisissez un exemple. "
            "Les étapes utiles et les unités seront précisées dans la réponse.",
            first=True,
        )
        self.assistant_graph_frame = tk.Frame(content, bg=C["surface"],
                                              highlightbackground=C["border"],
                                              highlightthickness=1)
        if HAS_MATPLOTLIB:
            self.assistant_fig = Figure(figsize=(8, 2.7), dpi=90, facecolor="white")
            self.assistant_ax = self.assistant_fig.add_subplot(111)
            self.assistant_canvas = FigureCanvasTkAgg(
                self.assistant_fig, master=self.assistant_graph_frame)
            self.assistant_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

    def remplir_nlp(self, valeur: str):
        self.entree_nlp.delete(0, tk.END)
        self.entree_nlp.insert(0, valeur)

    def _soumettre_exemple(self, valeur: str):
        self.remplir_nlp(valeur)
        self.executer_nlp()

    def _ajouter_message_assistant(self, message: str, first: bool = False):
        self.resultat_nlp.config(state=tk.NORMAL)
        if not first and self.conversation_count:
            self.resultat_nlp.insert(tk.END, "\n" + "─" * 58 + "\n", "divider")
        self.resultat_nlp.insert(tk.END, message + "\n", "answer")
        if not first:
            self.conversation_count += 1
        self.resultat_nlp.see(tk.END)
        self.resultat_nlp.config(state=tk.DISABLED)

    def effacer_conversation(self):
        self.resultat_nlp.config(state=tk.NORMAL)
        self.resultat_nlp.delete("1.0", tk.END)
        self.resultat_nlp.config(state=tk.DISABLED)
        self.conversation_count = 0
        self._ajouter_message_assistant("Nouvelle conversation. Quel problème souhaitez-vous résoudre ?", first=True)

    def executer_nlp(self):
        entree = self.entree_nlp.get().strip()
        if not entree:
            return
        domaine, commande, params = self.nlp.interpreter(entree)
        if domaine is not None and commande is not None:
            texte = self.nlp.executer(domaine, commande, params)
            if domaine == "fonction_analyse":
                self._tracer_fonction_assistant(entree)
            elif hasattr(self, "assistant_graph_frame"):
                self.assistant_graph_frame.grid_forget()
            domaines_noms = {
                "calcul": "🧮 Calcul", "equation": "📐 Équation", "derivee": "∂ Dérivée",
                "integrale": "∫ Intégrale", "stats": "📊 Statistiques", "regression": "📉 Régression",
                "binom": "🎲 Binomiale", "normale": "🔔 Normale", "cinema": "🎬 Cinématique",
                "dyn": "⚡ Dynamique", "quant": "⚛️ Quantique", "onde": "🌊 Ondes/Énergie",
                "matrice": "🔷 Matrice", "conversion": "📏 Conversion", "constante": "⚛️ Constante",
                "graphique": "📈 Graphique",
                "physique": "⚛️ Physique", "reference": "📚 Références",
                "fonction_analyse": "📈 Fonction",
            }
            domain_label = domaines_noms.get(domaine, domaine)
            answer = texte
        else:
            domain_label = "Question à préciser"
            answer = (
                "Je ne peux pas encore interpréter cette formulation sans risque d’erreur. "
                "Précisez l’opération, les grandeurs connues et leurs unités.\n"
                "Exemples : « résous 2x + 5 = 15 » ; "
                "« masse 2 kg, vitesse 3 m/s : énergie cinétique ? »."
            )
        self.resultat_nlp.config(state=tk.NORMAL)
        if self.conversation_count:
            self.resultat_nlp.insert(tk.END, "\n" + "─" * 58 + "\n", "divider")
        self.resultat_nlp.insert(tk.END, f"Vous · {domain_label}\n{entree}\n\n", "question")
        self.resultat_nlp.insert(tk.END, f"MathCalc · résolution\n{answer}\n", "answer")
        self.conversation_count += 1
        self.resultat_nlp.see(tk.END)
        self.resultat_nlp.config(state=tk.DISABLED)
        self.status.config(text=f"Résolution terminée — domaine : {domaine}" if domaine else "Question non reconnue")

    def _tracer_fonction_assistant(self, question: str):
        """Trace, dans la réponse courante, la fonction analysée par SymPy."""
        if not HAS_MATPLOTLIB or not HAS_NUMPY:
            return
        match = re.search(
            r"(?:f\s*\(\s*x\s*\)|y)\s*=\s*(.+?)(?=\s+(?:(?:et\s+)?(?:trouve|donne|calcule|résous|resous))|[,;]|$)",
            question, flags=re.IGNORECASE,
        )
        if not match:
            return
        try:
            x_symbol = sp.Symbol("x", real=True)
            expr = sp.sympify(self.moteur._normaliser(match.group(1).strip()), locals={"x": x_symbol})
            roots = sp.solve(sp.Eq(expr, 0), x_symbol)
            real_roots = [float(sp.re(sp.N(root))) for root in roots
                          if abs(float(sp.im(sp.N(root)))) < 1e-9]
            xmin = min([-5.0] + [root-2 for root in real_roots])
            xmax = max([5.0] + [root+2 for root in real_roots])
            x_values = np.linspace(xmin, xmax, 800)
            function = sp.lambdify(x_symbol, expr, modules=["numpy"])
            y_values = np.asarray(function(x_values), dtype=float)
            y_values = np.where(np.isfinite(y_values), y_values, np.nan)
            self.assistant_ax.clear()
            self.assistant_ax.plot(x_values, y_values, color=C["primary"], linewidth=2.2,
                                   label=f"f(x) = {sp.sstr(expr)}")
            self.assistant_ax.axhline(0, color="#334155", linewidth=.8)
            self.assistant_ax.axvline(0, color="#334155", linewidth=.8)
            if real_roots:
                self.assistant_ax.scatter(real_roots, [0]*len(real_roots), color="#e11d48",
                                          zorder=4, label="Zéros réels")
            self.assistant_ax.set_xlabel("x")
            self.assistant_ax.set_ylabel("f(x)")
            self.assistant_ax.grid(True, alpha=.25)
            self.assistant_ax.legend(loc="best", fontsize=8)
            self.assistant_fig.tight_layout()
            self.assistant_canvas.draw()
            self.assistant_graph_frame.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        except Exception:
            self.assistant_graph_frame.grid_forget()

    # ---------- Historique ----------
    def _onglet_historique(self):
        frame = self._creer_onglet("Historique", "🕒")
        self.texte_historique = scrolledtext.ScrolledText(frame, wrap=tk.WORD, font=("Consolas", 10),
                                                          bg=C["surface"], relief=tk.FLAT, bd=1,
                                                          highlightbackground=C["border"], highlightthickness=1)
        self.texte_historique.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        bf = tk.Frame(frame, bg=C["bg"]); bf.pack(fill=tk.X, padx=10, pady=4)
        self._ajouter_bouton(bf, "Actualiser", self.actualiser_historique, "🔄", width=150)
        self._ajouter_bouton(bf, "Effacer", self.effacer_historique, "🗑", bg=C["danger"], width=150)
        self.actualiser_historique()

    def actualiser_historique(self):
        self.texte_historique.delete("1.0", tk.END)
        if not self.moteur.historique:
            self.texte_historique.insert(tk.END, "Historique vide.")
        else:
            self.texte_historique.insert(tk.END, "\n".join(self.moteur.historique))
    def effacer_historique(self):
        self.moteur.historique.clear(); self.actualiser_historique()

    def _verifier_dependances(self):
        manq = []
        if not HAS_SYMPY: manq.append("sympy")
        if not HAS_NUMPY: manq.append("numpy")
        if not HAS_MATPLOTLIB: manq.append("matplotlib")
        if manq:
            self.status.config(text=f"Dépendances manquantes : {', '.join(manq)}")

    def run(self):
        self.root.mainloop()


def main():
    root = tk.Tk()
    app = MathCalcApp(root)
    app.run()


if __name__ == "__main__":
    main()
