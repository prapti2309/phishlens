# PhishLens — Phase 3: Dataset Expansion Report

## 1. Datasets Evaluated & Merged

| Dataset | Source | Licence | Raw Rows | Label Mapping |
| :--- | :--- | :--- | :---: | :--- |
| **UCI SMS Spam Collection v.1** | [UCI ML Repository](https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection) | CC BY 4.0 | 5,572 | `ham -> 0`, `spam -> 1` |
| **Smishing_Dataset (`Combined-Labeled-Dataset.csv`)** | [GitHub (`shaghayegh-hp/Smishing_Dataset`)](https://raw.githubusercontent.com/shaghayegh-hp/Smishing_Dataset/main/Combined-Labeled-Dataset.csv) | Public GitHub Research Repository | 84,863 | `0 (non-smishing/ham) -> 0`, `1 (smishing/spam) -> 1` |

- **Manifest:** Recorded in `data/dataset_manifest.json`.
- **Compatibility Note:** Both datasets cover short-form messaging (SMS/smishing). Generic commercial spam is grouped under `1` alongside smishing/phishing lures, which is preserved in documentation.

## 2. Deduplication & Source-Aware Splitting

- **Combined rows before deduplication:** `89,359`
- **Unique rows after deduplication on `cleaned_text`:** `73,078`
  - **Legitimate (`0`):** `44,910` (`61.45%`)
  - **Phishing / Scam (`1`):** `28,168` (`38.55%`)
- **Source-Aware Stratified Splits (`random_state=42`):**
  - `expanded_train.csv`: `51,154`
  - `expanded_val.csv`: `10,962`
  - `expanded_test.csv`: `10,962`
- **Original Benchmark Preserved:** `data/processed/train.csv`, `val.csv`, and `test.csv` (UCI-only) remain untouched.
