# Hinglish Scam Detection — Rules vs ML Research

> **Headline result:** on scam templates the systems had never seen, an
> 11-rule keyword engine reached **F1 0.984**, TF-IDF ML models only
> **~0.70**, and a rules-OR-ML hybrid caught **every scam (recall 1.000)**.
> Random splits scored a misleading 100% — template-held-out evaluation is
> the honest test. (Synthetic data; see Limitations before citing.)

A small research-style study by **Sudhanshu Tomar** comparing three approaches
to detecting Hindi/Hinglish (code-mixed Hindi-English) SMS/WhatsApp scams:
a keyword rule engine, TF-IDF machine-learning classifiers, and hybrids.
It grew out of [FraudShield AI](https://fraudshield-ai-o62y.vercel.app), a
deployed scam-detector web app for Indian users.

**Showcase site:** [`index.html`](index.html) in this repo is a self-contained
static page presenting the study, with a live in-browser replica of the
11-rule engine. Deploy it as-is on Vercel (import the repo, no build command)
or GitHub Pages (Settings → Pages → deploy from branch, root folder).

## Research question

Scam messages in India are often written in Hinglish, a low-resource
code-mixed language with almost no public labelled datasets. With only a
small dataset available, does a hand-written rule engine or a trained ML
classifier generalise better to **new scam wordings the system has never
seen**?

## Method

- **Dataset:** 800 labelled messages (400 scam / 400 genuine), generated from
  20 scam templates (UPI cashback, KYC fraud, digital arrest, lottery,
  part-time job, electricity disconnect, parcel/customs, OTP fraud, …) and
  20 genuine templates (bank credits/debits, OTP warnings, bills, delivery
  updates, …) modelled on real Indian message patterns.
- **Honest evaluation:** instead of a random train/test split — which gave a
  misleading 100% accuracy because train and test shared templates — the
  test set holds out **entire templates** (5 scam + 5 genuine) that the
  models never saw during training. This measures generalisation to unseen
  scam phrasing.
- **Models:** TF-IDF (word 1–2 grams) + Logistic Regression, Multinomial
  Naive Bayes, Linear SVM; a weighted keyword rule engine (11 rules, the
  approach used in FraudShield AI); and OR/AND hybrids of rules + ML.
- Metrics: accuracy, precision, recall, F1, confusion matrix; grouped
  5-fold cross-validation (groups = templates) for the ML models.

## Results (held-out templates, 198 test messages)

| Approach | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Rule engine (keyword baseline) | 0.985 | 1.000 | 0.969 | **0.984** |
| TF-IDF + Logistic Regression | 0.742 | 0.800 | 0.625 | 0.702 |
| TF-IDF + Naive Bayes | 0.748 | 0.811 | 0.625 | 0.706 |
| TF-IDF + Linear SVM | 0.737 | 0.789 | 0.625 | 0.698 |
| Hybrid (rules OR ML) | 0.924 | 0.865 | **1.000** | 0.927 |
| Hybrid (rules AND ML) | 0.803 | 1.000 | 0.594 | 0.745 |

Grouped 5-fold cross-validation F1 (groups = templates): Logistic Regression
0.773 ± 0.144, Naive Bayes 0.727 ± 0.216, Linear SVM 0.758 ± 0.172.
Full per-model confusion matrices are in
[`results/metrics.json`](results/metrics.json); the hybrid (rules OR ML)
confusion matrix is charted in
[`results/confusion_matrix.svg`](results/confusion_matrix.svg)
(87 TN / 15 FP / 0 FN / 96 TP).

## Findings

1. **With little data, rules generalise better than ML.** The rule engine
   reached F1 0.984 on unseen templates, while ML models trained on 602
   messages only reached ~0.70 — they memorised training phrasing and missed
   new scam wordings (recall 0.625).
2. **The OR-hybrid catches every scam (recall 1.000)** at the cost of more
   false alarms (15 genuine messages flagged). For fraud protection, missing
   a scam is costlier than a false warning, so this trade-off can be the
   right design choice — which is why FraudShield AI combines instant rules
   with an LLM deep-check.
3. **Random splits lie on template data.** The same ML models scored 100%
   under a random split. Template-held-out evaluation is essential for
   honest numbers on synthetic or templated corpora.

## Limitations (read before citing numbers)

- The dataset is **synthetic** (template-generated), not collected from real
  users. Absolute numbers will not transfer directly to real traffic.
- 800 messages is small; ML results would likely improve with a larger,
  real, diverse corpus — collecting and labelling one (with consent and
  privacy redaction) is the natural next step.
- Only Hinglish in Roman script; Devanagari Hindi and other Indian languages
  are future work.

## Future work

- Collect a real, consented, redacted Hinglish scam corpus.
- Fine-tune a multilingual transformer (e.g. MuRIL / IndicBERT) and compare.
- Character n-gram TF-IDF for spelling variation robustness.
- Calibrated risk scores instead of binary labels.

## Run it

```bash
pip install -r requirements.txt   # scikit-learn only
python3 generate_dataset.py       # regenerate the dataset (seeded)
python3 train_and_evaluate.py     # train + template-held-out evaluation
```

Both scripts are seeded, so a fresh run reproduces the identical dataset
and metrics. Outputs: `data/hinglish_sms_dataset.csv`,
`results/metrics.json`, `results/confusion_matrix.svg`.

## Repo layout

| Path | What it is |
|---|---|
| `index.html` | Static showcase site (results, method, live rule-engine demo) |
| `generate_dataset.py` | Builds the 800-message synthetic dataset from 40 templates |
| `train_and_evaluate.py` | Rule engine + TF-IDF models + hybrids, held-out evaluation |
| `data/hinglish_sms_dataset.csv` | 800 labelled messages (`message,label,template_id`) |
| `results/metrics.json` | Accuracy / precision / recall / F1 / confusion matrices |
| `results/confusion_matrix.svg` | Confusion-matrix chart for the OR-hybrid |
