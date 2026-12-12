"""
Train and evaluate the public-key family classifier.

RQ1: accuracy on a stratified held-out test set, plus 5-fold cross-validation.
RQ2: confusion matrix, classification report, feature importance.
RQ3: hold out two algorithm configs (RSA-4096 and ML-DSA-87) entirely from
     training, then test on them. Their family labels stay in the test set.
Writes results/metrics.txt and model/tree.joblib (trained on all data for the CLI).
"""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

from features import FEATURE_COLUMNS

HERE = os.path.dirname(os.path.abspath(__file__))
FAMILIES = ["RSA", "ECC", "PQC"]
HELD_OUT = ["RSA-4096", "ML-DSA-87"]
SEED = 42
MAX_DEPTH = 4


def make_tree():
    return DecisionTreeClassifier(max_depth=MAX_DEPTH, random_state=SEED)


def make_logreg():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))


def main():
    df = pd.read_csv(os.path.join(HERE, "data", "dataset.csv"))
    X = df[FEATURE_COLUMNS]
    y = df["family"]
    out_lines = []

    def log(s=""):
        print(s)
        out_lines.append(s)

    # RQ1: stratified split and cross-validation
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=SEED)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    log("RQ1: Can a model tell the families apart?")
    log(f"Training keys: {len(X_tr):,} | Test keys: {len(X_te):,}")
    for name, model in [("Logistic regression (baseline)", make_logreg()),
                        ("Decision tree (main)", make_tree())]:
        model.fit(X_tr, y_tr)
        acc = accuracy_score(y_te, model.predict(X_te))
        cv_scores = cross_val_score(model, X, y, cv=cv)
        log(f"  {name}: test accuracy {acc:.2%} | 5-fold CV {cv_scores.mean():.2%} "
            f"(+/- {cv_scores.std():.2%})")

    # RQ2: confusion matrix and feature importance for the main model
    tree = make_tree().fit(X_tr, y_tr)
    pred = tree.predict(X_te)
    log("\nRQ2: Where does the main model make mistakes?")
    log("Confusion matrix (rows = true, columns = predicted), order RSA, ECC, PQC:")
    log(str(pd.DataFrame(confusion_matrix(y_te, pred, labels=FAMILIES),
                         index=FAMILIES, columns=FAMILIES)))
    log(classification_report(y_te, pred, labels=FAMILIES, zero_division=0))
    log("Feature importance (decision tree):")
    for feat, imp in sorted(zip(FEATURE_COLUMNS, tree.feature_importances_),
                            key=lambda t: -t[1]):
        log(f"  {feat}: {imp:.2%}")

    # RQ3: unseen key sizes
    train_mask = ~df["config"].isin(HELD_OUT)
    model_rq3 = make_tree().fit(X[train_mask], y[train_mask])
    test_df = df[~train_mask]
    probs = model_rq3.predict_proba(test_df[FEATURE_COLUMNS])
    preds = model_rq3.classes_[probs.argmax(axis=1)]
    conf = probs.max(axis=1)

    log("\nRQ3: Does the model work on configs it never saw in training?")
    log(f"Held out: {', '.join(HELD_OUT)} ({len(test_df):,} keys)")
    for cfg in HELD_OUT:
        sub = test_df["config"] == cfg
        true_family = test_df.loc[sub, "family"].iloc[0]
        p = pd.Series(preds[sub.values]).value_counts()
        log(f"  {cfg} (true family {true_family}): predicted {dict(p)}, "
            f"mean confidence {conf[sub.values].mean():.2%}")
    rq3_acc = accuracy_score(test_df["family"], preds)
    log(f"  Family accuracy on held-out configs: {rq3_acc:.2%}")

    # Final model for the CLI, trained on all data
    os.makedirs(os.path.join(HERE, "model"), exist_ok=True)
    joblib.dump(make_tree().fit(X, y), os.path.join(HERE, "model", "tree.joblib"))
    log("\nSaved model/tree.joblib (trained on all keys for the command-line tool).")

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "metrics.txt"), "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
