"""Train ML classifiers on the Hinglish scam dataset and compare them
against a keyword rule-engine baseline (the approach used in FraudShield AI).

Models: TF-IDF (word n-grams 1-2) + Logistic Regression, Multinomial Naive
Bayes, Linear SVM. 80/20 stratified split + 5-fold cross-validation.
Outputs results/metrics.json and a confusion-matrix chart.
"""
import csv, json, re, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

msgs, labels, templates = [], [], []
with open("data/hinglish_sms_dataset.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        msgs.append(row["message"]); labels.append(int(row["label"])); templates.append(row["template_id"])

# Honest evaluation: hold out entire TEMPLATES the model never saw in training,
# so it must generalise to new scam wordings instead of memorising templates.
# (A random split gives a misleading 100% because train/test share templates.)
import random
random.seed(7)
scam_t = sorted({t for t in templates if t.startswith("scam")})
gen_t = sorted({t for t in templates if t.startswith("genuine")})
test_templates = set(random.sample(scam_t, 5)) | set(random.sample(gen_t, 5))
X_train = [m for m, t in zip(msgs, templates) if t not in test_templates]
y_train = [y for y, t in zip(labels, templates) if t not in test_templates]
X_test = [m for m, t in zip(msgs, templates) if t in test_templates]
y_test = [y for y, t in zip(labels, templates) if t in test_templates]
print(f"Train {len(X_train)} / Test {len(X_test)} (held-out templates: {sorted(test_templates)})")

# --- Rule-engine baseline: keyword scoring like FraudShield's engine ---
RULES = [
    (r"otp (bata|share|confirm|dalein)", 35), (r"pin dalein|upi pin", 30),
    (r"click karein|link par|claim karein", 20), (r"lottery|jeeta|prize|free iphone", 25),
    (r"cbi|police station|arrest", 35), (r"band ho jayega|kaat diya|deactivate", 20),
    (r"registration fee|processing fee|security deposit|file charge", 30),
    (r"double paisa|guaranteed return", 30), (r"bit\.ly|tinyurl|\.xyz|\.top|\.click", 25),
    (r"qr code scan", 25), (r"turant|abhi|2 ghante", 10),
]
def rule_predict(text):
    score = sum(w for pat, w in RULES if re.search(pat, text.lower()))
    return 1 if score >= 30 else 0

def evaluate(name, y_pred):
    return {
        "model": name,
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred), 4),
        "recall": round(recall_score(y_test, y_pred), 4),
        "f1": round(f1_score(y_test, y_pred), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
    }

results = [evaluate("Rule engine (keyword baseline)", [rule_predict(m) for m in X_test])]

models = {
    "TF-IDF + Logistic Regression": LogisticRegression(max_iter=1000),
    "TF-IDF + Naive Bayes": MultinomialNB(),
    "TF-IDF + Linear SVM": LinearSVC(),
}
for name, clf in models.items():
    pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)), ("clf", clf)])
    from sklearn.model_selection import GroupKFold
    cv = cross_val_score(pipe, msgs, labels, cv=GroupKFold(5), groups=templates, scoring="f1")
    pipe.fit(X_train, y_train)
    r = evaluate(name, pipe.predict(X_test))
    r["cv_f1_mean"] = round(cv.mean(), 4)
    r["cv_f1_std"] = round(cv.std(), 4)
    results.append(r)

# Hybrid: rule engine OR ML model (either one flags scam) — FraudShield's design
hybrid_pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
                        ("clf", LogisticRegression(max_iter=1000))])
hybrid_pipe.fit(X_train, y_train)
ml_pred = hybrid_pipe.predict(X_test)
rule_pred = [rule_predict(m) for m in X_test]
results.append(evaluate("Hybrid (rules OR ML)", [max(a, b) for a, b in zip(rule_pred, ml_pred)]))
results.append(evaluate("Hybrid (rules AND ML)", [min(a, b) for a, b in zip(rule_pred, ml_pred)]))

os.makedirs("results", exist_ok=True)
with open("results/metrics.json", "w") as f:
    json.dump({"dataset_size": len(msgs), "test_size": len(y_test), "results": results}, f, indent=2)

for r in results:
    print(f"{r['model']:38s} acc={r['accuracy']:.3f} prec={r['precision']:.3f} "
          f"rec={r['recall']:.3f} f1={r['f1']:.3f} cm={r['confusion_matrix']}")

# --- Confusion matrix chart for best ML model (pure-python SVG, no matplotlib) ---
best = max(results[1:], key=lambda r: r["f1"])
(tn, fp), (fn, tp) = best["confusion_matrix"]
cells = [(tn, "True Negative\n(genuine sahi)"), (fp, "False Positive\n(genuine ko scam bola)"),
         (fn, "False Negative\n(scam miss hua)"), (tp, "True Positive\n(scam pakda)")]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="560" height="420" font-family="sans-serif">',
       f'<text x="280" y="30" text-anchor="middle" font-size="16" font-weight="bold">Confusion Matrix — {best["model"]}</text>']
colors = ["#2e7d32", "#c62828", "#c62828", "#2e7d32"]
for i, ((val, label), color) in enumerate(zip(cells, colors)):
    x, y = 80 + (i % 2) * 210, 60 + (i // 2) * 160
    svg.append(f'<rect x="{x}" y="{y}" width="200" height="150" rx="10" fill="{color}" opacity="0.85"/>')
    svg.append(f'<text x="{x+100}" y="{y+70}" text-anchor="middle" font-size="36" fill="white" font-weight="bold">{val}</text>')
    for j, line in enumerate(label.split("\n")):
        svg.append(f'<text x="{x+100}" y="{y+100+j*18}" text-anchor="middle" font-size="13" fill="white">{line}</text>')
svg.append("</svg>")
with open("results/confusion_matrix.svg", "w") as f:
    f.write("\n".join(svg))
print("Saved results/metrics.json and results/confusion_matrix.svg")
