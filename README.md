# EREBUS

EREBUS is an experimental mathematics assistant. The current browser prototype provides a ChatGPT-style chat interface for entering maths questions and receiving calculated results with working.

## Try it on a phone

After GitHub Pages finishes deploying, open:

https://ovho57.github.io/Erebus/

If the site is not yet published, open **Settings → Pages** and confirm that the deployment source is **GitHub Actions**. Then check the **Actions** tab for the Pages workflow.

## Current browser prototype

The mobile-friendly interface is in `docs/index.html`. It currently includes:

- A chat-style question and answer interface.
- Basic arithmetic with brackets, powers, percentages, and the standard order of operations.
- Symbolic algebra operations through the Nerdamer browser library, including simplifying expressions, solving supported one-variable equations, expanding, and factorising.
- Basic differentiation and integration support.
- A lightweight topic label to help identify the kind of question.

The browser maths library is loaded from a public CDN, so an internet connection is required for symbolic algebra and calculus. Basic arithmetic is evaluated locally in the page.

## Important limitations

This is an early prototype, not a general-purpose AI system. It does not solve every maths question. Geometry, trigonometry, statistics, probability, and many word problems still need dedicated solvers. Some explanations are short summaries of the operations performed, not a complete derivation of every algebraic transformation.

The topic label in the current web interface is a simple rule-based indicator. It is not the trained ENN-01 model. The Python ENN-01 implementation remains a separate experimental two-class router for Basic Mathematics and Algebra; it does not calculate answers.

## Python classifier

The original Python classifier is in `intelligence/enn01.py`. It is a small educational neural-network experiment. Its scores are not verified real-world accuracy.

## Development direction

1. Improve arithmetic and algebra coverage.
2. Add independent answer checks and more transparent working.
3. Connect a properly evaluated topic classifier.
4. Add specialist solvers for geometry, functions, trigonometry, calculus, and statistics.
5. Expand the test suite using independently written questions.

## License

No license has been added yet. All rights reserved by default until a license is selected.
