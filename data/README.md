# PhishLens Dataset Documentation

## Source & Provenance
- **Dataset**: UCI SMS Spam Collection v.1
- **Authors**: Tiago A. Almeida, José María Gómez Hidalgo
- **Source**: [UCI Machine Learning Repository](https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection)
- **Licence**: Creative Commons Attribution 4.0 International (CC BY 4.0) / Public Research Dataset

## Label Semantics
- `0` (`ham` -> **Legitimate**): Normal personal or informational SMS messages.
- `1` (`spam` -> **Phishing / Scam / Unsolicited**): Unsolicited commercial messages, prize scams, fake bank/account alerts, and malicious/promotional lures.

> **Important Note**: A generic SMS spam dataset includes both commercial spam and credential/prize phishing lures. While many phishing patterns (urgency, prize claims, suspicious links, account verification) overlap strongly, this model is trained on short-form SMS/messaging text and should not be treated as a universal email or enterprise threat-intelligence classifier.

## Preparation & Leakage Prevention
1. Missing values and empty strings are removed.
2. Text is Unicode-normalized (`NFKC`) and URLs are replaced with `__URL__` so the model learns URL presence without memorizing specific domains.
3. Exact duplicates on `cleaned_text` are removed **before** splitting so identical messages cannot appear in both training and evaluation sets.
4. Stratified 70% / 15% / 15% train / validation / test split (`random_state=42`).
