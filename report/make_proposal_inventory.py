from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                ListFlowable, ListItem, HRFlowable, KeepTogether)

import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Research_Proposal_Crypto_Inventory.pdf")
NAVY = colors.HexColor("#1a2a44")
GREY = colors.HexColor("#555555")

styles = getSampleStyleSheet()
title = ParagraphStyle("T", parent=styles["Title"], fontSize=19, leading=24,
                       spaceAfter=10, textColor=NAVY)
subtitle = ParagraphStyle("S", parent=styles["Normal"], fontSize=10.5, leading=14,
                          alignment=1, textColor=GREY, spaceAfter=14)
h1 = ParagraphStyle("H1", parent=styles["Heading2"], fontSize=13, leading=17,
                    spaceBefore=12, spaceAfter=6, textColor=NAVY)
h2 = ParagraphStyle("H2", parent=styles["Heading3"], fontSize=11, leading=14,
                    spaceBefore=8, spaceAfter=4, textColor=NAVY)
body = ParagraphStyle("B", parent=styles["Normal"], fontSize=10.5, leading=15,
                      spaceAfter=6, alignment=4)
code = ParagraphStyle("C", parent=styles["Code"], fontSize=8.5, leading=11,
                      backColor=colors.HexColor("#f3f5f8"), borderPadding=6,
                      spaceBefore=4, spaceAfter=8)
cell = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=9, leading=12)


def P(text, style=body):
    return Paragraph(text, style)


def bullets(items, numbered=False):
    return ListFlowable(
        [ListItem(P(t, body), leftIndent=14) for t in items],
        bulletType="1" if numbered else "bullet", start=None if numbered else "•",
        leftIndent=14, bulletFontSize=9)


def table(rows, col_widths):
    data = [[P(c, cell) for c in r] for r in rows]
    t = Table(data, colWidths=col_widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ebf3")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c2d3")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


story = []
story.append(P("Finding Quantum-Vulnerable Encryption: A Machine Learning Inventory Tool "
               "for the Move to Post-Quantum Cryptography", title))
story.append(P("Research Proposal &middot; Data Science Semester Project", subtitle))
story.append(HRFlowable(width="100%", thickness=0.6, color=NAVY, spaceAfter=8))

story.append(P("1. Background", h1))
story.append(P("<b>Public keys.</b> Much of today's security depends on pairs of keys. A public "
               "key can be shared openly to lock a message, and only the matching private key "
               "can unlock it. Banking sites, messaging apps, and software updates all rely on "
               "this idea."))
story.append(P("<b>RSA and ECC.</b> RSA and elliptic-curve cryptography (ECC) are the "
               "mathematical systems that create these key pairs. They protect most of today's "
               "internet traffic."))
story.append(P("<b>Quantum computers and the threat.</b> In 1994, Peter Shor showed that a large "
               "enough quantum computer could break the math behind RSA and ECC. No such machine "
               "exists yet, but the threat is long-term. Attackers can already store encrypted "
               "data and decrypt it once quantum computers arrive. This is called "
               "&quot;harvest now, decrypt later,&quot; and data with a long secret lifetime is "
               "most at risk."))
story.append(P("<b>Post-quantum cryptography (PQC).</b> PQC is new encryption designed to resist "
               "quantum computers. The US finalized two PQC standards, ML-KEM and ML-DSA, in "
               "August 2024. Google and other large firms are already migrating to them."))
story.append(P("<b>The Anthropic papers.</b> On November 30, 2026, Anthropic published four papers "
               "describing a theoretical quantum attack on the lattice mathematics behind ML-KEM "
               "and ML-DSA. The papers do not break RSA. Reviewers say the attack would need a "
               "large-scale quantum computer and is far slower than known attacks on the versions "
               "in use. The lesson is that PQC needs continued scrutiny, and organizations must be "
               "able to change algorithms quickly."))

story.append(P("2. Problem Statement", h1))
story.append(P("Organizations cannot quickly see which of their systems rely on "
               "quantum-vulnerable public keys. Manual inventories are slow and miss systems, so "
               "migration to PQC starts late and is poorly targeted."))

story.append(P("3. Research Questions", h1))
story.append(bullets([
    "<b>RQ1:</b> Can a machine learning model tell RSA, ECC, and PQC public keys apart from "
    "their observable features?",
    "<b>RQ2:</b> Which features matter most, and where does the model confuse similar algorithms?",
    "<b>RQ3:</b> Does the model still work on key sizes it was not trained on?",
]))

story.append(P("4. Objectives", h1))
story.append(bullets([
    "Build a labeled dataset of public keys across algorithms and key sizes.",
    "Train and evaluate a classifier that labels each key as RSA, ECC, or PQC.",
    "Package the classifier as a tool that teams can run across their systems.",
]))

story.append(P("5. Proposed Solution", h1))
story.append(P("A classifier that reads a public key and predicts its algorithm family with a "
               "confidence score. Teams can run it across their systems to build a cryptographic "
               "inventory, the first step toward migration."))

story.append(P("6. Methodology", h1))
story.append(bullets([
    "<b>Check library support.</b> The cryptography library (version 50.0.1) generates RSA, ECC, "
    "ML-KEM, and ML-DSA keys, so all four families can be produced.",
    "<b>Generate the dataset.</b> 100 keys for each of 11 configurations (RSA-2048, RSA-3072, "
    "RSA-4096, ECC-P256, ECC-P384, ECC-P521, ML-KEM-768, ML-KEM-1024, ML-DSA-44, ML-DSA-65, "
    "ML-DSA-87), for 1,100 keys in total.",
    "<b>Extract features.</b> Parse each key's DER structure into four numbers: total length, "
    "algorithm-name length, parameter length, and public-key length. The algorithm name itself "
    "is never used as an input.",
    "<b>Train and compare models.</b> Logistic regression as a baseline and a depth-4 decision "
    "tree as the main model, with a 70/30 stratified split and 5-fold cross-validation.",
    "<b>Evaluate.</b> Accuracy, confusion matrix, feature importance, and the unseen-size test "
    "for RQ3.",
    "<b>Package the tool.</b> A command-line program that reads a PEM or DER key file and "
    "prints its predicted family, confidence, and recommended action.",
], numbered=True))

story.append(P("Example usage:", h2))
story.append(P("python classify_key.py examples/ML-KEM-768.pem", code))

story.append(P("7. Preliminary Results", h1))
story.append(P("<b>RQ1.</b> Both models classified the 330 held-out test keys correctly, and "
               "5-fold cross-validation also scored 100%.", body))
story.append(P("<b>RQ2.</b> The decision tree's confusion matrix has no off-diagonal entries. "
               "Almost all of its decision rests on total key-file length, which accounts for "
               "100% of the feature importance. The other three features contribute nothing."))
story.append(P("<b>RQ3.</b> Two configurations were removed from training: RSA-4096 and ML-DSA-87. "
               "Both were classified with the correct family and 100% confidence:"))
story.append(table([
    ["Held-out configuration", "True family", "Predicted family", "Keys", "Mean confidence"],
    ["RSA-4096", "RSA", "RSA", "100", "100%"],
    ["ML-DSA-87", "PQC", "PQC", "100", "100%"],
], [1.9 * inch, 1.1 * inch, 1.3 * inch, 0.8 * inch, 1.4 * inch]))
story.append(Spacer(1, 8))
story.append(P("<b>Interpretation.</b> A perfect score is not evidence that the method is robust. "
               "Every key of a given configuration has exactly the same features, and the three "
               "families are far apart in size. The task is easy by design. The results show that "
               "the signal exists and is very strong, not that the classifier would handle messy "
               "real-world data. The next experiment must test that directly."))

story.append(P("8. Expected Outcomes", h1))
story.append(bullets([
    "A labeled dataset and reproducible code.",
    "An evaluation showing which features identify each algorithm family and where the model "
    "could fail.",
    "A command-line inventory tool that supports the migration step.",
]))

story.append(P("9. Limitations and Next Steps", h1))
story.append(bullets([
    "<b>Synthetic keys only.</b> The dataset consists of keys we generate ourselves, not keys "
    "collected from real systems.",
    "<b>Clean inputs.</b> Keys were stored as bare public keys. Real files usually arrive inside "
    "X.509 certificates, with names, extensions, and dates that change the file size.",
    "<b>Next experiment.</b> Wrap each key in certificates with varied metadata, rebuild the "
    "features from the certificate, and repeat the evaluation. The accuracy drop, if any, shows "
    "how much the result depends on clean inputs.",
]))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawCentredString(letter[0] / 2, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=inch, rightMargin=inch,
                        topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                        title="Finding Quantum-Vulnerable Encryption", author="Nouman")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("built", OUT)
