# PhishLens Model Evaluation Report

- **Model Version**: `2.0.0`
- **Trained At (UTC)**: `2026-12-17T14:32:36.445579+00:00`
- **Dataset**: UCI SMS Spam Collection v.1 + Smishing_Dataset (deduplicated)
- **Total Deduplicated Samples**: 73078 (Train: 51154, Val: 10962, Test: 10962)
- **Selected Threshold**: `0.55`

## Test Set Performance

| Metric | Value |
| :--- | :--- |
| Accuracy | 0.9838 |
| Precision | 0.9835 |
| Recall | 0.9742 |
| F1-Score | 0.9788 |
| ROC-AUC | 0.9975 |
| PR-AUC | 0.9963 |
| False Positive Rate (FPR) | 0.0102 |
| False Negative Rate (FNR) | 0.0258 |

## Confusion Matrix (Test Set)

| | Predicted Legitimate (0) | Predicted Phishing/Scam (1) |
| :--- | :---: | :---: |
| **Actual Legitimate (0)** | TN = 6667 | FP = 69 |
| **Actual Phishing/Scam (1)** | FN = 109 | TP = 4117 |
