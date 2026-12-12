# PQC Key Inventory

A small tool that tells you whether a public key is **RSA**, **ECC**, or **post-quantum (PQC)**, so you can build a cryptographic inventory before migrating to post-quantum cryptography.

It comes in two parts:

- **Browser tool** (`docs/`): paste or upload a key and see the result. Everything runs in your browser; keys are never uploaded.
- **Python tools** (project root): generate a labeled dataset, train and evaluate the classifier, and classify key files from the command line.

## Why this exists

Public-key cryptography (RSA and ECC) is expected to be retired after 2030 under NIST's transition plan, and post-quantum standards ML-KEM and ML-DSA were finalized in August 2024. Organizations must first find where quantum-vulnerable keys are used. This tool automates the first step: reading a key file and labeling its family.

## Quick start: browser tool

1. Open `docs/index.html` in a browser, or enable GitHub Pages (see below) and visit the published link.
2. Paste a PEM public key, drop in a `.pem` or `.der` file, or click one of the example keys.
3. Read the family, the confidence, the four structural features, and the recommended action.

No installation is needed for the browser tool.

### Publish it with GitHub Pages

1. Open the repository's **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select the `main` branch and the `/docs` folder, then save.
4. The tool will be available at `https://<your-username>.github.io/pqc-key-inventory/`.

## Quick start: Python tools

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Classify a key file (PEM or DER):

```bash
python classify_key.py examples/ML-KEM-768.pem
```

Example output:

```
Predicted family: PQC
Confidence: 100.00%
Features:
  total_len: 1,202 bytes
  ...
Action: post-quantum key. Keep it under review as PQC research continues.
```

## Repository layout

| Path | Purpose |
|---|---|
| `docs/index.html` | Browser tool (the page you open or publish) |
| `docs/classifier.js` | Browser parser: reads the key structure and applies the rules |
| `docs/tree_rules.js` | Decision rules, generated from the trained model (do not edit) |
| `docs/examples.js` | Example keys for the browser tool (generated) |
| `features.py` | Structural feature extraction for Python |
| `build_dataset.py` | Generates the labeled dataset of 1,100 keys |
| `train_eval.py` | Trains and evaluates the models, and saves `model/tree.joblib` |
| `classify_key.py` | Command-line classifier |
| `scripts/export_js.py` | Exports the trained tree to `docs/tree_rules.js` |
| `scripts/export_examples_js.py` | Bundles `examples/` into `docs/examples.js` |
| `scripts/check_parity.js` | Checks that the browser code matches the Python tool |
| `data/dataset.csv` | The labeled dataset (features and labels only) |
| `examples/` | One example PEM key per configuration |
| `model/tree.joblib` | Trained decision tree used by `classify_key.py` |
| `results/metrics.txt` | Output of the last training and evaluation run |
| `report/` | Script that builds the research proposal PDF |

## How it works

1. **Structure, not names.** The tool reads the DER encoding of a public key (the SubjectPublicKeyInfo) and measures four lengths: the whole structure, the algorithm-name field, the parameters, and the key material. It never uses the algorithm name as an input.
2. **Labels.** Each training key is generated with the `cryptography` library and labeled by its family (RSA, ECC, or PQC).
3. **Model.** A depth-limited decision tree maps the four lengths to a family. Its rules are exported to plain JavaScript, so the browser tool runs the same logic.
4. **Parity.** `scripts/check_parity.js` verifies that the browser tool and the Python tool agree on every example key and on every row of the dataset.

## Retraining and regenerating

```bash
python build_dataset.py        # regenerates data/dataset.csv and examples/ with new random keys
python train_eval.py           # trains, evaluates, writes results/metrics.txt and model/tree.joblib
python scripts/export_js.py    # regenerates docs/tree_rules.js from the trained model
python scripts/export_examples_js.py   # regenerates docs/examples.js from examples/
node scripts/check_parity.js   # confirms the browser and Python tools agree
```

Note: `build_dataset.py` uses random key generation without a fixed seed, so it produces a different dataset each time. The committed `data/dataset.csv` is the dataset behind the committed model. Run `train_eval.py` alone to reproduce the committed results from that file.

To check the parity script, Node.js 18 or newer is required.

## Results and limitations

The committed model scores 100% on the held-out test set and on the held-out key sizes (see `results/metrics.txt`). Treat this with care:

- **The task is easy by design.** Every key of the same configuration has identical structural features, and the three families differ greatly in size. The perfect scores show the signal exists, not that the method is robust.
- **The data is generated.** All keys were created by the tool's own code. No real systems were scanned.
- **Clean inputs.** Real certificates wrap keys with names, extensions, and dates that change file sizes. Testing on real certificates is the next step.
- **Limited feature set.** The trained tree relies almost entirely on the total length.

This is an inventory aid for migration planning. It is not a security control and does not replace a full cryptographic inventory.

## License

MIT. See `LICENSE`.
