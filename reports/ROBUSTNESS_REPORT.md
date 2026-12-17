# PhishLens — Phase 5: Cross-Domain Robustness Report

## 1. Dataset Distribution Differences (Training Splits)

| Metric | `uci_sms` (`n=3,610`) | `smishing_dataset` (`n=47,544`) |
| :--- | :---: | :---: |
| **Spam / Scam Rate** | `12.44%` | `40.53%` |
| **Avg Character Length** | `79.6` | `98.0` |
| **Avg Word Length** | `15.5` | `17.5` |
| **URL Rate (`__URL__`)** | `1.77%` | `8.29%` |

### Why Cross-Source Asymmetry Occurred
- `uci_sms` has a much lower URL rate (`1.77%` vs. `8.29%`) and lower scam prevalence (`12.44%` vs. `40.53%`), and lacks modern smishing templates (delivery, banking, KYC).
- Consequently, a model trained only on `uci_sms` produced `1,905` errors on `smishing_dataset` (`reports/cross_source_error_analysis.csv`, capped at 500 representative rows), primarily False Negatives on URL-heavy smishing lures.

## 2. Production Decision
- `A_combined_default` (`v2.0.0`: Word `(1, 2)` + Char `(3, 5)` + `LogisticRegression(C=5.0, class_weight="balanced")`, `threshold=0.55`) achieved the highest validation F1 (`0.9807`) and PR-AUC (`0.9964`), and `0.9838` accuracy / `0.9788` F1 / `0.9963` PR-AUC on `expanded_test.csv` (`FP=69`, `FN=109`).
- **Decision:** Retain **`v2.0.0`** as the production model.
