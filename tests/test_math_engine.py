import unittest

from mathematics.engine import MathInputError, solve_question


class MathEngineTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(solve_question("Calculate 2 + 2")["answer"], "4")

    def test_order_of_operations(self):
        self.assertEqual(solve_question("Evaluate 2 + 3 * 4")["answer"], "14")

    def test_linear_equation(self):
        result = solve_question("Solve 2x + 5 = 15")
        self.assertEqual(result["answer"], "x = 5")
        self.assertTrue(result["verified"])

    def test_quadratic_equation(self):
        result = solve_question("Solve x^2 - 5x + 6 = 0")
        self.assertIn("2", result["answer"])
        self.assertIn("3", result["answer"])
        self.assertTrue(result["verified"])

    def test_simplification(self):
        self.assertEqual(solve_question("Simplify 3x + 2x")["answer"], "5*x")

    def test_expansion(self):
        self.assertEqual(solve_question("Expand 2(x + 4)")["answer"], "2*x + 8")

    def test_factorisation(self):
        self.assertEqual(solve_question("Factorise x^2 - 9")["answer"], "(x - 3)*(x + 3)")

    def test_differentiation(self):
        result = solve_question("Differentiate x^3 + 2x")
        self.assertEqual(result["answer"], "3*x**2 + 2")
        self.assertTrue(result["verified"])

    def test_integration(self):
        result = solve_question("Integrate 3x^2")
        self.assertEqual(result["answer"], "x**3 + C")
        self.assertTrue(result["verified"])

    def test_rejects_code(self):
        with self.assertRaises(MathInputError):
            solve_question("__import__('os').system('echo bad')")

    def test_rejects_unsupported_system(self):
        with self.assertRaises(MathInputError):
            solve_question("Solve x + y = 4")


if __name__ == "__main__":
    unittest.main()
