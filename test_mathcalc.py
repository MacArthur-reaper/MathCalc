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
        self.assertEqual(domain, "dyn")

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

    def test_unknown_question_is_not_guessed(self):
        self.assertEqual(self.nlp.interpreter("salut comment ça va")[0], None)


if __name__ == "__main__":
    unittest.main()
