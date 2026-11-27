import unittest
from intelligence.enn01 import ENN01

class ENN01Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = ENN01()

    def test_returns_known_label(self):
        result = self.model.predict("Solve x + 5 = 12")
        self.assertIn(result["classification"], ("Basic Mathematics", "Algebra"))

    def test_result_contains_feature_signals(self):
        result = self.model.predict("Calculate 8 + 5")
        self.assertIn("variable_detected", result["features"])
        self.assertIn("notice", result)

if __name__ == "__main__":
    unittest.main()
