# PhishLens — Phase 3: Model Comparison

All models were trained on `expanded_train.csv` (`51,154` rows) using the same `FeatureUnion` (word n-grams `(1, 2)` + char_wb n-grams `(3, 5)`) and evaluated on `expanded_test.csv` (`10,962` rows) at `threshold=0.50`. Full metrics are in `reports/updated_evaluation.json`.

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | PR-AUC | FP | FN | Inference (ms/msg) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LogisticRegression** | 0.9835 | 0.9805 | 0.9766 | 0.9785 | 0.9975 | 0.9963 | 82 | 99 | 0.4133 |
| **MultinomialNB** | 0.9709 | 0.9559 | 0.9692 | 0.9625 | 0.9930 | 0.9914 | 189 | 130 | 0.4319 |
| **LinearSVC_Calibrated** | 0.9843 | 0.9826 | 0.9766 | 0.9796 | 0.9974 | 0.9963 | 73 | 99 | 0.3383 |

## Decision
- **Logistic Regression** is retained as the production baseline: `LinearSVC_Calibrated` offers only a `+0.0011` F1 difference while requiring 3-fold CV calibration and losing direct single-model `coef_` explainability.

## Validation Threshold Sweep (Logistic Regression on `expanded_val.csv`)

| Threshold | Precision | Recall | F1-Score | FP | FN |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 0.35 | 0.9703 | 0.9832 | 0.9767 | 127 | 71 |
| 0.40 | 0.9762 | 0.9808 | 0.9785 | 101 | 81 |
| 0.45 | 0.9803 | 0.9794 | 0.9799 | 83 | 87 |
| 0.50 | 0.9829 | 0.9775 | 0.9802 | 72 | 95 |
| 0.55 | 0.9854 | 0.9761 | 0.9807 | 61 | 101 |
| 0.60 | 0.9882 | 0.9730 | 0.9806 | 49 | 114 |
