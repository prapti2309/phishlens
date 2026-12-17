# PhishLens — Phase 4: Production Model Report

## 1. Model Artefact & Versioning
- **Model Name:** `TF-IDF (Word 1-2 + Char 3-5) + LogisticRegression`
- **Model Version:** `2.0.0`
- **Dataset Version:** `2.0.0-expanded`
- **Dataset:** UCI SMS Spam Collection v.1 + `Smishing_Dataset` (`73,078` deduplicated samples: `51,154` train / `10,962` val / `10,962` test)
- **Hyperparameters:** `word_ngram_range=(1, 2)`, `char_ngram_range=(3, 5)`, `C=5.0`, `class_weight="balanced"`
- **Selected Threshold:** `0.55` (selected on `expanded_val.csv`, `val F1=0.9807`)

## 2. Performance & Resource Footprint
- **Model Load Time:** `2,249.63 ms` (cached once at startup via `@st.cache_resource`)
- **Single-Message Prediction Latency:** `3.02 ms`
- **Peak Load Memory:** `44.47 MB`
