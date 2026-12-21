"""Tests de régression du moteur et de l'interpréteur, sans interface graphique."""
import unittest

from MathCalc import InterpreteurNaturel, MoteurCalcul


class TestInterpreteur(unittest.TestCase):
    def setUp(self):
        self.moteur = MoteurCalcul()
        self.nlp = InterpreteurNaturel(self.moteur)

    def run_query(self, text):
        domain, command, params = self.nlp.interpreter(text)
        self.assertIsNotNone(domain, f"Requête non reconnue : {text}")
        return domain, self.nlp.executer(domain, command, params)

    def test_arithmetic_natural_language(self):
        domain, result = self.run_query("combien font 25 + 37 * 2")
        self.assertEqual(domain, "calcul")
        self.assertIn("99", result)

    def test_equation(self):
        domain, result = self.run_query("résous 2x + 5 = 15")
        self.assertEqual(domain, "equation")
        self.assertIn("5", result)

    def test_derivative_precedes_generic_calculation(self):
        domain, result = self.run_query("calcule la dérivée de x^2 + 3x")
        self.assertEqual(domain, "derivee")
        self.assertIn("2*x+3", result.replace(" ", ""))

    def test_statistics_and_physics_are_routed(self):
        domain, _ = self.run_query("moyenne de 1 2 3 4 5")
        self.assertEqual(domain, "stats")
        domain, _ = self.run_query("énergie cinétique de masse 2 vitesse 3")
        self.assertEqual(domain, "physique")
        self.assertIn("9 J", self.nlp.executer(domain, "énergie cinétique de masse 2 vitesse 3"))

    def test_combined_function_plot_and_roots(self):
        question = (
            "trace la courbe de f(x)=3x^3+3x^2+3 "
            "trouve les valeur de x pour f(x)=0"
        )
        domain, result = self.run_query(question)
        self.assertEqual(domain, "fonction_analyse")
        self.assertIn("Factorisation", result)
        self.assertIn("Résolution de f(x) = 0", result)
        self.assertIn("-1.46557", result)
        self.assertIn("graphique", result.lower())

    def test_physics_uses_named_quantities_and_si_formula(self):
        cases = [
            ("Quelle est l’énergie cinétique d’une masse de 2 kg allant à 3 m/s ?", "9 J"),
            ("Quelle force faut-il pour accélérer une masse de 5 kg à 2 m/s² ?", "10 N"),
            ("Quelle distance parcourt un objet à vitesse 10 m/s pendant 5 secondes ?", "50 m"),
        ]
        for question, expected in cases:
            with self.subTest(question=question):
                domain, result = self.run_query(question)
                self.assertEqual(domain, "physique")
                self.assertIn(expected, result)
                self.assertIn("Substitution", result)

    def test_physics_converts_supported_input_units_to_si(self):
        domain, result = self.run_query(
            "Énergie cinétique : masse 200 g, vitesse 36 km/h"
        )
        self.assertEqual(domain, "physique")
        self.assertIn("m = 0.2", result)
        self.assertIn("v = 10", result)
        self.assertIn("10 J", result)

    def test_physics_can_isolate_a_requested_unknown(self):
        domain, result = self.run_query(
            "Quelle vitesse pour une énergie cinétique de 9 J et une masse de 2 kg ?"
        )
        self.assertEqual(domain, "physique")
        self.assertIn("v = 3 m/s", result)

    def test_sound_speed_multi_part_problem(self):
        question = (
            "Vitesse initiale V1=23 km/h, masse 2.5 tonnes, accélère de 23 km "
            "toutes les 3 secondes : combien de temps jusqu’à la vitesse du son "
            "et combien de G subit un passager de 80 kg ?"
        )
        domain, result = self.run_query(question)
        self.assertEqual(domain, "physique_scenario")
        self.assertIn("158.061 s", result)
        self.assertIn("0.217162 G", result)
        self.assertIn("Hypothèse explicite", result)

    def test_light_speed_problem_rejects_newtonian_reachability(self):
        question = (
            "V1=30km/h et accélère de 20m/s^2 jusqu'à atteindre la vitesse de la lumière, "
            "quelle est la force G qu'il subit au début et à la fin"
        )
        domain, result = self.run_query(question)
        self.assertEqual(domain, "physique_relativiste")
        self.assertIn("temps pour atteindre exactement c est infini", result)
        self.assertIn("2.039", result)
        self.assertIn("physiquement invalide", result)

    def test_g_force_formula(self):
        domain, result = self.run_query(
            "Combien de G pour une accélération de 9.80665 m/s² ?"
        )
        self.assertEqual(domain, "physique")
        self.assertIn("1 G", result)

    def test_natural_arithmetic_and_square_root(self):
        domain, result = self.run_query("calcule 3 fois 4")
        self.assertEqual(domain, "calcul")
        self.assertIn("12", result)
        domain, result = self.run_query("Quelle est la racine carrée de 144 ?")
        self.assertEqual(domain, "calcul")
        self.assertIn("12", result)

    def test_physics_requests_missing_values_instead_of_guessing(self):
        domain, result = self.run_query("calcule l’énergie cinétique d’une masse de 2 kg")
        self.assertEqual(domain, "physique")
        self.assertIn("vitesse", result.lower())
        self.assertIn("il me manque", result.lower())

    def test_reference_library_is_used_by_assistant(self):
        domain, result = self.run_query("formule de l’énergie cinétique")
        self.assertEqual(domain, "reference")
        self.assertIn("Ec = m*v**2/2", result)
        domain, result = self.run_query("constante G")
        self.assertEqual(domain, "constante")
        self.assertIn("6.6743e-11", result)

    def test_advanced_statistics_summary(self):
        domain, result = self.run_query("stats 1 2 3 4 5")
        self.assertEqual(domain, "stats")
        self.assertIn("Variance échantillon", result)
        self.assertIn("Q1 / Q2 / Q3 = 2 / 3 / 4", result)
        self.assertIn("IC 95 %", result)

    def test_advanced_probability_distributions(self):
        cases = [
            ("probabilité binomiale n=10 p=0.5 au plus 3", "0.171875"),
            ("Poisson lambda 3 au plus 2", "0.42319"),
            ("Hypergéométrique N=50 K=5 n=10 k=2", "0.209"),
            ("Bayes 0.01 0.99 0.95", "16.6667 %"),
            ("Normale entre -1 et 1 0 1", "0.682689"),
        ]
        for question, expected in cases:
            with self.subTest(question=question):
                domain, result = self.run_query(question)
                self.assertIn(expected, result)

    def test_advanced_trigonometry(self):
        domain, result = self.run_query("simplifie sin(x)^2 + cos(x)^2")
        self.assertEqual(domain, "trig")
        self.assertIn("Résultat exact : 1", result)
        domain, result = self.run_query("résous sin(x) = 1/2")
        self.assertEqual(domain, "trig")
        self.assertIn("pi/6", result)
        self.assertIn("5*pi/6", result)
        domain, result = self.run_query("cos(60°)")
        self.assertEqual(domain, "trig")
        self.assertIn("Résultat exact : 1/2", result)

    def test_urn_problem_with_white_replacement(self):
        question = (
            "détermine le nombre de fois qu'il est possible de tirer une boule bleue "
            "dans un sac contenant 100 boules donc 23% sont rouge, 34% sont verte, "
            "6% sont noir et le reste est bleu, après chaque tirage les boules sont "
            "remplacées par des boules blanches"
        )
        domain, result = self.run_query(question)
        self.assertEqual(domain, "urne")
        self.assertIn("Part bleue restante", result)
        self.assertIn("37 %", result)
        self.assertIn("Nombre initial de boules bleues : 37", result)
        self.assertIn("au maximum, on peut tirer 37 boule(s) bleue(s)", result)
        self.assertIn("probabilité cumulée", result)

    def test_unknown_question_is_not_guessed(self):
        self.assertEqual(self.nlp.interpreter("salut comment ça va")[0], None)


if __name__ == "__main__":
    unittest.main()
