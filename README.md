# EREBUS

EREBUS is an experimental mathematics-intelligence project. Its first milestone is a small question router that identifies whether a prompt is more likely to belong to **Basic Mathematics** or **Algebra**.

## Try the mobile browser demo

A static browser demo is available in `docs/index.html`. It runs directly in a modern phone or desktop browser and does not require Python, Codespaces, or a server.

### Enable the public site

1. Open the repository's **Settings** on GitHub.
2. Open **Pages** in the left sidebar.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.
4. Open the **Actions** tab and wait for the **Deploy EREBUS mobile test site** workflow to finish successfully.
5. Open the published URL shown in the Pages settings. It should be:

   https://ovho57.github.io/Erebus/

The repository includes a workflow at `.github/workflows/pages.yml` that publishes the `docs/` folder whenever it changes on the `main` branch. The first deployment may take a few minutes.

## Current milestone: ENN-01

ENN-01 is a small feed-forward neural network with:
- 5 input features extracted from the question text
- 8 hidden neurons
- 2 output classes: Basic Mathematics and Algebra

The network is trained on a small, handcrafted example set. This is an educational prototype, not a general-purpose maths solver. Its model score is not a verified probability or a benchmark of real-world accuracy.

The mobile browser demo is a lightweight JavaScript implementation of the same 5–8–2 network design. The Python implementation remains available for local development.

## Run locally with Python

Requires Python 3.9 or newer. No third-party packages are required.

```bash
git clone https://github.com/Ovho57/Erebus.git
cd Erebus
python main.py
```

Open **http://127.0.0.1:8000** in a browser.

Enter a question and select **Classify question**. The page sends the prompt to the local Python server, which runs ENN-01 and returns the predicted class, model scores, and detected input signals.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## API

- `GET /` — local browser testing page
- `GET /api/health` — server status
- `POST /api/classify` — classify a JSON body such as:

```json
{"question": "Solve 3x + 4 = 19"}
```

## Project status

This repository contains the first classifier experiment and two testing interfaces: a local Python-backed page under `web/` and a static mobile demo under `docs/`. It does **not** yet solve arithmetic or algebra problems. The next major milestone is the mathematics engine, followed by independent answer verification and step-by-step explanations.

## Limitations

- The training examples are small and handcrafted.
- Unfamiliar wording can cause incorrect classifications.
- A high model score does not mean the classifier is accurate on unseen questions.
- The classifier routes questions; it does not calculate answers.
- The static browser demo and Python implementation use the same network design but separate implementations; they are not guaranteed to produce identical scores.

## Planned development

1. Build a reliable basic mathematics engine.
2. Build an algebra solver.
3. Add independent verification.
4. Generate clear, step-by-step explanations.
5. Expand and evaluate the classifier on a held-out dataset.
6. Build a desktop interface.

## License

No license has been added yet. All rights reserved by default until a license is selected.
