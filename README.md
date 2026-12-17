# PhishLens

**PhishLens** is a local, explainable AI-powered phishing and scam detection platform built with Python, Scikit-learn, SQLite, and Streamlit.

## Why a Trained Classifier Instead of an LLM API?
- **Zero external dependencies & privacy**: Messages are analysed 100% locally without sending potentially sensitive text to third-party LLM APIs.
- **Deterministic & auditable**: Predictions come from a reproducible TF-IDF + Logistic Regression pipeline with inspectable feature weights (`tfidf * coefficient`), rather than opaque prompt completions.
- **Low latency & zero API cost**: Local inference runs in milliseconds.

## Architecture
- `app.py` & `pages/`: Streamlit UI styled with the **Signal Noir** design system (`Analyse`, `History`, `Model Insights`, `About`).
- `src/preprocessing.py`: Unicode normalization, URL masking (`__URL__`), and input validation.
- `src/train.py`: Reproducible training, validation-set hyperparameter/threshold selection, and held-out test evaluation.
- `src/predict.py`: Loads the fitted `Joblib` pipeline once at startup and serves local inference.
- `src/url_inspector.py`: Static URL extraction and lexical/structural heuristics (never visits or resolves URLs).
- `src/risk_scoring.py`: Combines text model risk (70%) and URL risk (30%), explicitly handling messages without URLs.
- `src/explainability.py`: Extracts per-message TF-IDF feature contributions, heuristic suspicious phrases, and URL warnings.
- `src/database.py`: Parameterized SQLite persistence (`phishlens.db`).

## Dataset Source & Licence
- **UCI SMS Spam Collection v.1** (Tiago A. Almeida & José María Gómez Hidalgo)
- Labels: `0` (`ham` -> Legitimate), `1` (`spam` -> Phishing / Scam / Unsolicited).
- Deduplicated on cleaned text before stratified 70% / 15% / 15% train / validation / test splitting.

## Setup & Usage

1. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Prepare the dataset and train the model:**
   ```bash
   python scripts/prepare_dataset.py
   python src/train.py
   ```

3. **Run the test suite:**
   ```bash
   pytest -v
   ```

4. **Launch the application:**
   ```bash
   streamlit run app.py
   ```

## Model Limitations
- Trained on short-form SMS messages; long-form corporate emails or novel zero-day lures may behave differently.
- Heuristic risk bands (`0–29` Low risk, `30–59` Caution, `60–100` High risk) are application-defined and never a guarantee of safety.
