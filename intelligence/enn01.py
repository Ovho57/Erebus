"""ENN-01: small experimental maths-question router.

This is a learning prototype, not a maths solver. It classifies a prompt as
Basic Mathematics or Algebra. The tiny training set is illustrative and does
not establish real-world accuracy.
"""
import math
import random
import re

LABELS = ("Basic Mathematics", "Algebra")

def extract_features(text):
    s = text.lower()
    words = set(re.findall(r"[a-z]+", s))
    has_variable = bool(re.search(r"\b[a-z]\b", s)) or bool(re.search(r"[0-9][a-z]|[a-z][0-9]", s))
    equation = "=" in s
    algebra_terms = bool(words & {"solve", "simplify", "factorise", "factorize", "expand", "equation", "inequality", "expression", "variable"})
    algebra_structure = bool(re.search(r"[a-z]\s*[+*/-]|[+*/-]\s*[a-z]", s))
    basic_terms = bool(words & {"calculate", "evaluate", "add", "subtract", "multiply", "divide", "percentage", "fraction", "ratio"})
    only_arithmetic = bool(re.fullmatch(r"[\d\s().,+*/%^-]+", s))
    return [
        float(has_variable),
        float(equation),
        float(algebra_terms),
        float(algebra_structure),
        float(basic_terms or only_arithmetic),
    ]

def sigmoid(x):
    x = max(-30.0, min(30.0, x))
    return 1.0 / (1.0 + math.exp(-x))

class ENN01:
    def __init__(self):
        rng = random.Random(41)
        self.w1 = [[rng.uniform(-0.7, 0.7) for _ in range(5)] for _ in range(8)]
        self.b1 = [0.0] * 8
        self.w2 = [[rng.uniform(-0.7, 0.7) for _ in range(8)] for _ in range(2)]
        self.b2 = [0.0] * 2
        self._train()

    def _forward(self, x):
        h = [sigmoid(sum(w * v for w, v in zip(row, x)) + b)
             for row, b in zip(self.w1, self.b1)]
        out = [sigmoid(sum(w * v for w, v in zip(row, h)) + b)
               for row, b in zip(self.w2, self.b2)]
        return h, out

    def _train(self):
        examples = [
            ("Calculate 8 + 5", 0), ("Find 20% of 80", 0),
            ("Evaluate 6 * 7", 0), ("Add 3/4 and 1/2", 0),
            ("Divide 144 by 12", 0), ("Find the ratio of 4 to 9", 0),
            ("What is 15 squared", 0), ("Calculate 2.5 + 4.1", 0),
            ("Solve x + 5 = 12", 1), ("Simplify 3x + 2x", 1),
            ("Factorise x squared + 5x + 6", 1),
            ("Expand 2(x + 4)", 1), ("Find x in 3x = 18", 1),
            ("Solve 2x - 7 = 9", 1), ("Simplify 4a + 3a - 2", 1),
            ("Factorize x squared - 9", 1),
        ]
        data = [(extract_features(q), y) for q, y in examples]
        rng = random.Random(17)
        for _ in range(1800):
            rng.shuffle(data)
            for x, label in data:
                h, out = self._forward(x)
                targets = [1.0 if i == label else 0.0 for i in range(2)]
                delta2 = [(out[i] - targets[i]) * out[i] * (1-out[i]) for i in range(2)]
                delta1 = []
                for j in range(8):
                    back = sum(delta2[k] * self.w2[k][j] for k in range(2))
                    delta1.append(back * h[j] * (1-h[j]))
                lr = 0.12
                for k in range(2):
                    for j in range(8):
                        self.w2[k][j] -= lr * delta2[k] * h[j]
                    self.b2[k] -= lr * delta2[k]
                for j in range(8):
                    for i in range(5):
                        self.w1[j][i] -= lr * delta1[j] * x[i]
                    self.b1[j] -= lr * delta1[j]

    def predict(self, question):
        features = extract_features(question)
        _, scores = self._forward(features)
        winner = max(range(2), key=lambda i: scores[i])
        confidence = round(scores[winner] * 100, 1)
        return {
            "question": question,
            "classification": LABELS[winner],
            "confidence": confidence,
            "scores": {LABELS[i]: round(scores[i] * 100, 1) for i in range(2)},
            "features": {
                "variable_detected": bool(features[0]),
                "equals_sign_detected": bool(features[1]),
                "algebra_keyword_detected": bool(features[2]),
                "variable_operation_detected": bool(features[3]),
                "basic_math_signal_detected": bool(features[4]),
            },
            "notice": "Experimental ENN-01 routing prototype. It classifies the topic; it does not solve the question. Confidence is a model score, not a proven probability."
        }
