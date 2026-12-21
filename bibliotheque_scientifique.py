"""Référentiel local de constantes SI et de relations physiques usuelles.

Les expressions sont volontairement simples et interprétées par SymPy dans
MathCalc ; les métadonnées affichées proviennent du même référentiel que le solveur.
"""

CONSTANTES = {
    "c": {"nom": "Vitesse de la lumière dans le vide", "valeur": 299_792_458.0, "unite": "m·s⁻¹", "symbole": "c"},
    "vson": {"nom": "Vitesse du son dans l’air sec à 20 °C (approx.)", "valeur": 343.0, "unite": "m·s⁻¹", "symbole": "vₛₒₙ"},
    "g": {"nom": "Accélération de la pesanteur standard", "valeur": 9.80665, "unite": "m·s⁻²", "symbole": "g₀"},
    "G": {"nom": "Constante gravitationnelle", "valeur": 6.67430e-11, "unite": "m³·kg⁻¹·s⁻²", "symbole": "G"},
    "h": {"nom": "Constante de Planck", "valeur": 6.62607015e-34, "unite": "J·s", "symbole": "h"},
    "hbar": {"nom": "Constante de Planck réduite", "valeur": 1.054571817e-34, "unite": "J·s", "symbole": "ħ"},
    "k": {"nom": "Constante de Boltzmann", "valeur": 1.380649e-23, "unite": "J·K⁻¹", "symbole": "kB"},
    "e": {"nom": "Charge élémentaire", "valeur": 1.602176634e-19, "unite": "C", "symbole": "e"},
    "me": {"nom": "Masse de l’électron", "valeur": 9.1093837015e-31, "unite": "kg", "symbole": "mₑ"},
    "mp": {"nom": "Masse du proton", "valeur": 1.67262192369e-27, "unite": "kg", "symbole": "mₚ"},
    "Na": {"nom": "Constante d’Avogadro", "valeur": 6.02214076e23, "unite": "mol⁻¹", "symbole": "Nₐ"},
    "R": {"nom": "Constante molaire des gaz parfaits", "valeur": 8.314462618, "unite": "J·mol⁻¹·K⁻¹", "symbole": "R"},
    "epsilon0": {"nom": "Permittivité du vide", "valeur": 8.8541878128e-12, "unite": "F·m⁻¹", "symbole": "ε₀"},
    "mu0": {"nom": "Perméabilité du vide", "valeur": 1.25663706212e-6, "unite": "H·m⁻¹", "symbole": "μ₀"},
    "atm": {"nom": "Atmosphère standard", "valeur": 101325.0, "unite": "Pa", "symbole": "atm"},
    "sigma": {"nom": "Constante de Stefan–Boltzmann", "valeur": 5.670374419e-8, "unite": "W·m⁻²·K⁻⁴", "symbole": "σ"},
}

FORMULES = {
    "poids": {"nom": "Poids", "equation": "P = m*g", "inconnue": "P", "variables": {"m": ("masse", "kg"), "g": ("pesanteur", "m/s²")}, "unite": "N", "mots": ("poids",)},
    "force": {"nom": "Deuxième loi de Newton", "equation": "F = m*a", "inconnue": "F", "variables": {"m": ("masse", "kg"), "a": ("accélération", "m/s²")}, "unite": "N", "mots": ("force", "newton")},
    "facteur_g": {"nom": "Facteur de charge dû à l’accélération", "equation": "n = a/g", "inconnue": "n", "variables": {"a": ("accélération", "m/s²"), "g": ("pesanteur", "m/s²")}, "unite": "G", "mots": ("facteur g", "combien de g", "nombre de g", "g-force", "g force")},
    "energie_cinetique": {"nom": "Énergie cinétique", "equation": "Ec = m*v**2/2", "inconnue": "Ec", "variables": {"m": ("masse", "kg"), "v": ("vitesse", "m/s")}, "unite": "J", "mots": ("énergie cinétique", "energie cinetique", "cinétique", "cinetique")},
    "energie_potentielle": {"nom": "Énergie potentielle de pesanteur", "equation": "Ep = m*g*h", "inconnue": "Ep", "variables": {"m": ("masse", "kg"), "g": ("pesanteur", "m/s²"), "h": ("hauteur", "m")}, "unite": "J", "mots": ("énergie potentielle", "energie potentielle", "hauteur")},
    "mru_distance": {"nom": "Mouvement rectiligne uniforme", "equation": "d = v*t", "inconnue": "d", "variables": {"v": ("vitesse", "m/s"), "t": ("durée", "s")}, "unite": "m", "mots": ("distance", "parcouru", "parcourue", "mru")},
    "vitesse": {"nom": "Vitesse moyenne", "equation": "v = d/t", "inconnue": "v", "variables": {"d": ("distance", "m"), "t": ("durée", "s")}, "unite": "m/s", "mots": ("vitesse moyenne",)},
    "travail": {"nom": "Travail d’une force constante colinéaire", "equation": "W = F*d", "inconnue": "W", "variables": {"F": ("force", "N"), "d": ("distance", "m")}, "unite": "J", "mots": ("travail",)},
    "puissance": {"nom": "Puissance moyenne", "equation": "P = W/t", "inconnue": "P", "variables": {"W": ("travail", "J"), "t": ("durée", "s")}, "unite": "W", "mots": ("puissance",)},
    "onde": {"nom": "Relation fondamentale des ondes", "equation": "v = f*lam", "inconnue": "v", "variables": {"f": ("fréquence", "Hz"), "lam": ("longueur d’onde", "m")}, "unite": "m/s", "mots": ("onde", "longueur d'onde", "longueur d’onde", "fréquence")},
    "thermique": {"nom": "Énergie thermique (chaleur sensible)", "equation": "Q = m*c*deltaT", "inconnue": "Q", "variables": {"m": ("masse", "kg"), "c": ("capacité thermique massique", "J/(kg·K)"), "deltaT": ("variation de température", "K")}, "unite": "J", "mots": ("chaleur", "thermique", "température")},
    "electrique": {"nom": "Énergie électrique", "equation": "E = U*I*t", "inconnue": "E", "variables": {"U": ("tension", "V"), "I": ("courant", "A"), "t": ("durée", "s")}, "unite": "J", "mots": ("énergie électrique", "energie electrique")},
    "joule": {"nom": "Effet Joule", "equation": "E = R*I²*t", "inconnue": "E", "variables": {"R": ("résistance", "Ω"), "I": ("courant", "A"), "t": ("durée", "s")}, "unite": "J", "mots": ("effet joule",)},
}

CONSTANTES_ALIAS = {
    "lumiere": "c", "vitesse de la lumière": "c", "vitesse de la lumiere": "c",
    "vitesse du son": "vson",
    "pesanteur": "g", "gravitation": "G", "planck": "h", "boltzmann": "k",
    "avogadro": "Na", "electron": "me", "électron": "me", "proton": "mp",
    "permittivite": "epsilon0", "permittivité": "epsilon0",
}
