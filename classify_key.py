"""
Command-line inventory tool: predict the algorithm family of a public-key file.

Usage:
    python classify_key.py examples/ML-KEM-768.pem
    python classify_key.py some_key.der

Accepts PEM (SubjectPublicKeyInfo) or DER files. Prints the predicted family,
the confidence, and the structural features the model used.
"""
import os
import sys
import joblib
import pandas as pd
from features import features_from_der, load_key_bytes, FEATURE_COLUMNS

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(HERE, "model", "tree.joblib")


def main(argv):
    if len(argv) != 2:
        print("Usage: python classify_key.py <key-file>")
        return 2
    path = argv[1]
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return 2
    if not os.path.exists(MODEL_PATH):
        print("Model not found. Run train_eval.py first.")
        return 2

    try:
        feats = features_from_der(load_key_bytes(path))
    except (ValueError, IndexError):
        print(f"Could not read a public key from {path}. Expected PEM or DER SPKI.")
        return 1

    model = joblib.load(MODEL_PATH)
    row = pd.DataFrame([feats], columns=FEATURE_COLUMNS)
    probs = model.predict_proba(row)[0]
    best = probs.argmax()
    family = model.classes_[best]

    print(f"File: {os.path.basename(path)}")
    print(f"Predicted family: {family}")
    print(f"Confidence: {probs[best]:.2%}")
    print("Features:")
    for c in FEATURE_COLUMNS:
        print(f"  {c}: {feats[c]:,} bytes")
    if family == "PQC":
        print("Action: post-quantum key. Keep it under review as PQC research continues.")
    else:
        print("Action: quantum-vulnerable key. Add to the migration list.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
