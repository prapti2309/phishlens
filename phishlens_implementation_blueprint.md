# Explainable AI Threat Detection Platform

## Implementation Plan, Product Blueprint, and Technical Specification

**Working title:** PhishLens\
**Project type:** Explainable machine-learning security application\
**MVP principle:** Train and evaluate a real, locally runnable ML
classifier. Do not use an LLM or paid inference API to make the core
classification decision.

------------------------------------------------------------------------

## 1. Product vision

PhishLens analyses suspicious messages and links to help a user
understand whether content may be a phishing attempt, scam, spam, or
legitimate communication.

A user pastes a message such as:

> Congratulations! You've won ₹50,000. Verify your bank account
> immediately using this link.

The application should: 1. Classify the message using a trained
Scikit-learn model. 2. Inspect URLs found in the message using
explainable heuristic checks. 3. Calculate a combined risk score. 4.
Highlight suspicious phrases and URL indicators. 5. Explain which
signals influenced the result. 6. Store analysis history locally in
SQLite.

The product is a decision-support tool, not a guarantee that a message
is safe or malicious. Its interface must communicate uncertainty and
avoid presenting a probability as certainty.

### MVP success criteria

-   A user can paste text and receive a result in a few seconds on a
    normal laptop.
-   The classifier is trained from a documented dataset and evaluated on
    a held-out test set.
-   The result includes a label, calibrated or clearly described
    confidence, risk score, evidence, and limitations.
-   URLs are inspected independently of the text classifier.
-   The user can review and delete local analysis history.
-   The project runs without paid APIs or a hosted model service.

------------------------------------------------------------------------

## 2. Theme and visual direction options

Choose one visual system and apply it consistently to the dashboard,
analysis result, history, and settings.

### Theme A --- Signal Noir (recommended)

**Concept:** A professional security operations console.

-   Background: deep charcoal / near-black.
-   Surfaces: layered graphite panels with subtle borders.
-   Accent: electric cyan or restrained teal.
-   Risk states: amber for caution, red for high risk, green for low
    risk.
-   Typography: clean sans-serif, compact data labels, strong hierarchy.
-   Components: score ring, evidence cards, URL inspection rows,
    activity timeline.
-   Mood: technical, serious, credible, and portfolio-ready.

**Why choose it:** It makes the product feel like a focused security
tool without copying a generic hacker aesthetic. Use restrained glow
effects only for key status indicators.

### Theme B --- Trust & Clarity

**Concept:** A clean, approachable consumer security product.

-   Background: warm off-white.
-   Surfaces: white cards with soft neutral borders.
-   Accent: deep blue.
-   Risk states: accessible red, amber, and green.
-   Typography: readable and spacious.
-   Components: clear status banners, plain-language explanations,
    simple charts.
-   Mood: reassuring, accessible, and suitable for non-technical users.

**Why choose it:** Best if the intended audience is everyday users who
need clear explanations rather than a SOC-style dashboard.

### Theme C --- Terminal Intelligence

**Concept:** A data-dense analyst workstation inspired by developer
tools.

-   Background: dark navy / black.
-   Surfaces: compact panels and monospace data blocks.
-   Accent: lime or phosphor green, used sparingly.
-   Typography: monospace for technical evidence, sans-serif for
    explanations.
-   Components: event stream, feature inspection, compact tables, model
    diagnostics.
-   Mood: experimental, technical, and developer-focused.

**Why choose it:** Strong visual identity for a machine-learning
portfolio project, but avoid making all body text monospace or
sacrificing readability.

### Theme D --- Editorial Forensics

**Concept:** A premium investigation report rather than a hacker
dashboard.

-   Background: muted ivory or stone.
-   Surfaces: paper-like panels.
-   Accent: dark burgundy or ink blue.
-   Typography: editorial heading font paired with a modern sans-serif.
-   Components: evidence annotations, numbered findings, report-style
    analysis.
-   Mood: thoughtful, investigative, and distinctive.

**Why choose it:** Makes explainability the visual centre of the product
and differentiates it from common cybersecurity dashboards.

### Theme decision

**Recommended starting point: Signal Noir.** Build the component system
so colours and typography can be changed through design tokens later. Do
not spend time implementing four themes in the MVP. If the project is
later redesigned, Trust & Clarity is the strongest alternative for a
consumer-facing product.

------------------------------------------------------------------------

## 3. Scope

### MVP --- build these first

-   Single-message text input.
-   Text classification using TF-IDF + Logistic Regression.
-   URL extraction and heuristic inspection.
-   Combined risk score with a transparent scoring breakdown.
-   Suspicious phrase highlighting.
-   Plain-language explanation of the model's strongest signals.
-   SQLite analysis history.
-   Model evaluation report and reproducible training script.
-   Streamlit interface.

### Version 1.1 --- after the MVP works

-   CSV batch analysis.
-   Export an analysis as JSON or Markdown.
-   More detailed model diagnostics and threshold controls.
-   Domain allowlist / blocklist maintained locally.
-   Improved URL parsing and internationalised-domain display.
-   Optional feedback capture for false positives and false negatives.

### Explicitly out of scope for the first version

-   Browser extensions.
-   Email inbox integration.
-   Real-time web crawling.
-   Automatic opening of suspicious links.
-   LLM-generated verdicts.
-   Paid threat-intelligence APIs.
-   Deep-learning models before a classical baseline is properly
    evaluated.
-   Claims that the application can prove a message is safe.

------------------------------------------------------------------------

## 4. User journey

1.  User opens the PhishLens dashboard.
2.  User pastes a message into the analysis field.
3.  User selects **Analyse message**.
4.  The backend validates and normalises the input.
5.  The text model returns a class score.
6.  The URL module extracts and inspects URLs, if present.
7.  The scoring module combines the model and URL signals.
8.  The explanation module produces evidence grounded in model features
    and URL rules.
9.  The result screen displays the verdict, score, highlighted phrases,
    URL findings, and caveat.
10. The analysis is saved to SQLite and appears in History.

### Example output

**Input:** "Congratulations! You've won ₹50,000. Verify your bank
account immediately using this link."

**Illustrative result only --- not a model prediction:** - Verdict:
Suspicious - Risk score: 86/100 - Text model: High phishing likelihood -
URL inspection: Suspicious indicators found - Evidence: prize claim,
urgency, financial-account verification request, and link-based action -
Explanation: The classifier has learned associations between these
language patterns and phishing-labelled examples. The URL checks
independently identify structural warning signs.

The final score must be calculated from actual model output and URL
checks. Never hardcode the example above as a result.

------------------------------------------------------------------------

## 5. Technical architecture

``` text
                 STREAMLIT USER INTERFACE
                           |
                     Input validation
                           |
                  ANALYSIS ORCHESTRATOR
                    /             \
                   /               \
          TEXT CLASSIFIER       URL INSPECTOR
          TF-IDF vectorizer     URL extraction
          Logistic Regression  Structural heuristics
          class probabilities  Domain / IP checks
                   \               /
                    \             /
                  RISK AGGREGATION
                           |
                 EXPLANATION GENERATOR
                 phrase evidence + rules
                           |
                   RESULT NORMALISER
                           |
                 SQLITE ANALYSIS HISTORY
```

### Architectural principles

-   Keep model training separate from application inference.
-   Load the fitted vectorizer and classifier from versioned local
    artefacts.
-   Keep URL heuristics separate from the text model.
-   Keep risk aggregation deterministic, documented, and unit-tested.
-   Keep the UI thin: Streamlit should call service functions rather
    than contain business logic.
-   Do not fetch or open user-submitted URLs in the MVP.
-   Treat pasted messages and URLs as untrusted input.

------------------------------------------------------------------------

## 6. Recommended technology stack

  -----------------------------------------------------------------------
  Layer                   Technology              Responsibility
  ----------------------- ----------------------- -----------------------
  Language                Python 3.11+            Application and ML code

  Data processing         Pandas, NumPy           Dataset cleaning and
                                                  analysis

  ML                      Scikit-learn            TF-IDF, Logistic
                                                  Regression, evaluation

  NLP baseline            TF-IDF word and         Convert text into
                          character n-grams       sparse features

  URL parsing             `urllib.parse`, `re`    Extract and parse URLs

  URL domain handling     `tldextract`            Identify registrable
                                                  domains

  UI                      Streamlit               Dashboard and
                                                  interaction

  Persistence             SQLite, Python          Local analysis history
                          `sqlite3`               

  Model storage           `joblib`                Persist fitted pipeline

  Visualisation           Matplotlib / Plotly     Evaluation charts

  Testing                 pytest                  Unit and integration
                                                  tests

  Code quality            Ruff                    Linting and formatting

  Version control         Git + GitHub            Source control and
                                                  portfolio

  Environment             `venv` + `pip`          Reproducible local
                                                  setup
  -----------------------------------------------------------------------

### Why this stack

It is free, lightweight, well documented, and suitable for a student
portfolio project. A TF-IDF + Logistic Regression baseline is fast to
train, interpretable enough to inspect, and provides a meaningful
foundation for later experiments.

------------------------------------------------------------------------

## 7. Dataset strategy

The quality and provenance of the dataset matter more than model
complexity.

### Candidate data sources

Investigate reputable, legally usable sources such as: - Public SMS spam
datasets, including the UCI SMS Spam Collection. - Public phishing email
corpora with clear licences and provenance. - Public phishing URL
datasets, if URL classification is later trained separately. - A small,
manually authored set of synthetic examples for testing edge cases ---
kept separate from the main evaluation dataset.

Before using a dataset, record: - Original source and download
location. - Licence and permitted use. - Collection date or dataset
version. - Available labels and their definitions. - Number of records
per class. - Known limitations and possible duplication.

Do not scrape private messages or use personal data without permission.

### Label design

Start with a binary text classification task: - `0 = legitimate / ham` -
`1 = phishing or scam`

Be explicit that a binary dataset may combine different threat types. If
the dataset only labels generic spam, do not relabel it as phishing. The
training data must support the claims made by the product.

A later version can move to multi-class labels: - legitimate - spam -
phishing - scam / fraud

Only introduce multi-class classification when enough reliable labelled
examples exist for each class.

### Dataset preparation

1.  Load source files with Pandas.
2.  Standardise column names and label values.
3.  Remove empty rows.
4.  Remove exact duplicates.
5.  Inspect near-duplicates and repeated campaign messages.
6.  Check class distribution.
7.  Preserve a raw, unchanged copy of source data.
8.  Create a documented cleaned dataset.
9.  Split into train, validation, and test sets using stratification.
10. Where practical, use campaign-aware or source-aware splitting to
    reduce leakage from near-identical messages.

Do not balance the test set artificially. It should reflect a realistic
evaluation distribution or have its sampling design clearly documented.

### Leakage prevention

-   Split before fitting the vectorizer.
-   Fit TF-IDF only on training data.
-   Keep duplicates and near-duplicates from crossing split boundaries
    where possible.
-   Do not use test data to tune thresholds or select features.
-   Keep a final test set untouched until model selection is complete.

------------------------------------------------------------------------

## 8. Machine-learning pipeline

### Baseline model

Use a Scikit-learn `Pipeline` containing: 1. `TfidfVectorizer` 2.
`LogisticRegression`

Starting configuration to experiment with: - Word n-grams: `(1, 2)` -
Character n-grams: compare a separate character model or a combined
feature setup. - `min_df`: test a small range such as 2 and 3. -
`max_df`: test values such as 0.95 and 1.0. - `class_weight`: compare
`None` and `balanced`. - Logistic Regression regularisation: tune `C` on
validation data. - Set a fixed `random_state` where supported.

Do not assume these values are optimal. Track experiments and choose
based on validation performance.

### Why TF-IDF

TF-IDF gives more weight to terms that are informative within the corpus
and less weight to terms that appear everywhere. Word n-grams can
capture phrases such as "verify account", while character n-grams can
help with unusual spellings and obfuscation.

### Why Logistic Regression

It is fast, provides class scores, works well with sparse text features,
and supports inspection of feature coefficients. Coefficients are useful
global signals, but they are not a complete explanation of an individual
prediction.

### Training workflow

1.  Load and validate the cleaned dataset.
2.  Split data into train, validation, and test sets.
3.  Train a simple baseline.
4.  Record validation metrics.
5.  Tune vectorizer and classifier settings.
6.  Select the operating threshold based on the intended risk trade-off.
7.  Evaluate once on the untouched test set.
8.  Save the complete fitted pipeline.
9.  Save metadata: dataset version, feature settings, threshold,
    metrics, training date, and package versions.

### Model artefacts

Store generated files under `models/`, for example: -
`phishing_text_pipeline.joblib` - `model_metadata.json`

Never load joblib files from untrusted sources. Pickle-based formats can
execute code when loaded.

------------------------------------------------------------------------

## 9. Evaluation plan

Do not evaluate only with accuracy. A model that predicts the majority
class can appear accurate while missing many threats.

Report: - Confusion matrix. - Precision. - Recall. - F1-score. -
ROC-AUC. - PR-AUC / average precision, especially when classes are
imbalanced. - False-positive rate. - False-negative rate. - Per-class
support. - Inference latency on the development machine.

### Security-specific trade-off

-   False negative: a phishing message is classified as legitimate.
-   False positive: a legitimate message is flagged as suspicious.

For a security warning tool, missing threats can be costly, but
excessive false alarms make users ignore warnings. Choose the decision
threshold using validation data and explain the trade-off.

### Threshold selection

Logistic Regression's default 0.5 threshold is not automatically the
right operating point. Evaluate precision and recall at several
thresholds. Select one based on validation results and the product's
intended behaviour. Document the chosen threshold and do not tune it on
the test set.

### Calibration

A model's predicted probability is not automatically a well-calibrated
real-world probability. If the UI uses probability language, assess
calibration on held-out validation data and consider calibration methods
such as `CalibratedClassifierCV`. Otherwise label the value as a model
score rather than a literal probability of fraud.

### Robustness checks

Test: - Very short messages. - Long messages. - Messages with no URL. -
Messages with multiple URLs. - Misspellings and spacing tricks. -
Unicode lookalikes. - Messages containing both legitimate and suspicious
language. - Regional currency symbols and common Indian banking
terminology. - Out-of-domain messages unlike the training corpus.

Publish limitations alongside the metrics.

------------------------------------------------------------------------

## 10. URL inspection module

The URL module should provide deterministic, explainable checks. It
should not visit the URL.

### Extraction

-   Extract candidate URLs from text.
-   Handle common `http://`, `https://`, and `www.` forms.
-   Avoid treating trailing punctuation as part of the URL.
-   Parse with `urllib.parse`.
-   Normalise safely for comparison while preserving the original input
    for display.

### Initial heuristic checks

Possible indicators: - URL uses an IP address instead of a recognisable
hostname. - URL uses an unusual or misleading hostname. - Excessive
subdomain depth. - Unusually long URL. - Suspicious use of `@` or
confusing authority formatting. - Punycode / internationalised domain
indicator. - HTTPS absent. - Unusually many query parameters. -
Shortened URL domain. - Domain text contains brand-like terms but is not
the official domain --- only if an explicit, maintained comparison list
exists.

Important: HTTPS is not proof of legitimacy, and HTTP alone does not
prove phishing. A long URL or many subdomains are weak signals, not
definitive evidence.

### Safety requirements

-   Never automatically open a submitted link.
-   Never download content from the URL.
-   Do not resolve arbitrary hostnames in the MVP.
-   Escape and safely render URLs in the UI.
-   Display the hostname clearly and avoid making it clickable by
    default.
-   Protect against malformed input and excessively long strings.
-   Do not log secrets or URL query parameters unnecessarily.

### URL output schema

Each inspected URL should return: - Original URL text. - Parsed
hostname. - List of triggered checks. - Per-check severity or weight. -
URL risk score. - Plain-language explanation. - Any parsing error.

------------------------------------------------------------------------

## 11. Combined threat score

Keep the model score and URL score visible separately. A combined score
is a product heuristic, not a statistically calibrated probability.

Suggested first-pass design: - Text component: 70% of combined score. -
URL component: 30% of combined score. - If no URL exists, do not
silently assign a zero-risk URL score. Re-normalise the available
component or show that URL evidence was unavailable.

Example formula when both components exist:

``` text
combined_score = 0.70 * text_risk_score
               + 0.30 * url_risk_score
```

Both component scores are on a 0--100 scale.

### Important implementation notes

-   Convert the classifier output into a clearly defined text risk
    score.
-   Define how heuristic checks contribute to the URL score.
-   Cap the URL score at 100.
-   Avoid counting multiple highly correlated URL checks as independent
    proof.
-   Add unit tests for score boundaries and missing-URL behaviour.
-   Display a score breakdown so users can see where the result came
    from.

### Suggested display bands

These are UX bands, not universal security standards: - 0--29: Lower
risk - 30--59: Caution - 60--100: High risk

The classification label and risk band may differ. For example, a
message can be labelled suspicious by the classifier while the combined
score is in the caution range. Document the mapping and keep it
consistent.

------------------------------------------------------------------------

## 12. Explainability design

Explainability is a core differentiator. Do not generate generic
explanations that are not connected to the actual prediction.

### Global explanation

Show the model's most influential positive and negative features using
Logistic Regression coefficients: - Features associated with the
phishing class. - Features associated with the legitimate class.

Explain that these are learned corpus-level associations, not universal
rules.

### Per-message evidence

For the MVP: - Identify suspicious phrases using a transparent
phrase/rule list. - Show URL checks that actually fired. - Show the
model's top contributing TF-IDF features for the prediction, using a
documented method. - Distinguish model-derived evidence from
hand-written heuristic evidence.

A practical local explanation approach is to inspect the input's
non-zero TF-IDF features and multiply their feature values by the
corresponding Logistic Regression coefficients. Present the largest
positive and negative contributions with careful wording. Validate the
implementation against the pipeline's decision function.

### Highlighting

-   Highlight matched suspicious phrases in the original text.
-   Keep the original message readable.
-   Use labels or underlines in addition to colour so the UI remains
    accessible.
-   Do not imply every highlighted phrase is malicious in isolation.

### Explanation structure

Each result should answer: 1. What is the current verdict? 2. What did
the text model detect? 3. What did URL inspection detect? 4. Which parts
of the input contributed to the warning? 5. What should the user do
next?

Example safe advice: - Do not share passwords, OTPs, PINs, or card
details. - Do not use links in unexpected prize or account-warning
messages. - Open the organisation's official app or type its known
address yourself. - Contact the organisation through a verified channel.

------------------------------------------------------------------------

## 13. Streamlit application design

### Main navigation

1.  **Analyse** --- primary input and result.
2.  **History** --- previous local analyses.
3.  **Model Insights** --- evaluation metrics and model information.
4.  **About** --- scope, limitations, dataset provenance, and safety
    notes.

### Analyse page

-   Product name and concise description.
-   Large text area for the message.
-   Character count and input validation.
-   Analyse button.
-   Result summary with verdict and score.
-   Separate text and URL score components.
-   Evidence / explanation section.
-   Extracted URLs list.
-   Clear next-step safety advice.

### History page

-   Timestamp.
-   Short input preview.
-   Verdict.
-   Risk score.
-   Search or filter by verdict.
-   View details.
-   Delete individual record.
-   Clear all history with confirmation.

### Model Insights page

-   Dataset label counts.
-   Confusion matrix.
-   Precision, recall, F1, ROC-AUC, PR-AUC.
-   Selected threshold.
-   Model version and training timestamp.
-   A plain-language note about limitations.

### Accessibility and usability

-   Use readable contrast.
-   Do not communicate risk using colour alone.
-   Provide useful empty, loading, and error states.
-   Keep the primary analysis action obvious.
-   Avoid visual clutter and unnecessary animations.
-   Make long evidence lists collapsible.

------------------------------------------------------------------------

## 14. SQLite data model

Suggested table:

``` sql
CREATE TABLE analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    input_text TEXT NOT NULL,
    predicted_label TEXT NOT NULL,
    text_score REAL NOT NULL,
    url_score REAL,
    combined_score REAL NOT NULL,
    threshold REAL NOT NULL,
    explanation_json TEXT NOT NULL,
    model_version TEXT NOT NULL
);
```

Implementation notes: - Use parameterised SQL queries. - Store
timestamps in ISO 8601 format. - Store structured evidence as JSON
text. - Consider a configurable history retention limit. - Do not store
pasted content unless the user understands that local history is
enabled. - Provide a delete action and a clear-history action. - Do not
store credentials, OTPs, or sensitive personal data intentionally. Add a
visible warning not to paste secrets.

------------------------------------------------------------------------

## 15. Suggested repository structure

``` text
phishlens/
├── app.py
├── pages/
│   ├── 1_History.py
│   ├── 2_Model_Insights.py
│   └── 3_About.py
├── src/
│   └── phishlens/
│       ├── __init__.py
│       ├── config.py
│       ├── preprocessing.py
│       ├── train.py
│       ├── predict.py
│       ├── url_inspector.py
│       ├── risk_scoring.py
│       ├── explainability.py
│       ├── database.py
│       └── schemas.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
├── models/
│   ├── .gitkeep
│   └── model_metadata.json
├── reports/
│   ├── evaluation.md
│   └── figures/
├── tests/
│   ├── test_preprocessing.py
│   ├── test_predict.py
│   ├── test_url_inspector.py
│   ├── test_risk_scoring.py
│   └── test_database.py
├── scripts/
│   └── prepare_dataset.py
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

Do not commit private datasets, secrets, local databases, virtual
environments, or large generated artefacts unless the dataset licence
and repository policy permit it.

------------------------------------------------------------------------

## 16. Implementation phases and milestones

### Phase 0 --- Project setup

**Deliverables** - Git repository. - Python virtual environment. -
Dependency file. - Initial folder structure. - README with project
objective and scope.

**Done when:** The app environment installs cleanly and the repository
is organised.

### Phase 1 --- Dataset and baseline

**Tasks** - Select a dataset with appropriate labels and licence. -
Document source and limitations. - Clean and inspect the data. - Create
leakage-aware train, validation, and test splits. - Train TF-IDF +
Logistic Regression baseline. - Save evaluation metrics and confusion
matrix.

**Done when:** Training is reproducible and a held-out test report
exists.

### Phase 2 --- Prediction service

**Tasks** - Load the trained pipeline. - Validate input. - Return
predicted class and score. - Implement model metadata loading. - Add
tests for empty and malformed input.

**Done when:** A Python function can analyse text without Streamlit.

### Phase 3 --- URL inspection

**Tasks** - Extract URLs. - Parse hostnames. - Implement transparent
heuristic checks. - Calculate URL risk score. - Add tests for normal,
malformed, and suspicious-looking URLs.

**Done when:** URL findings are returned as structured evidence without
visiting the URLs.

### Phase 4 --- Risk and explanations

**Tasks** - Define score aggregation. - Handle messages with no URLs. -
Implement phrase highlighting. - Implement local feature contribution
output. - Separate ML evidence from URL heuristics. - Write unit tests
for scoring and explanation logic.

**Done when:** Each verdict has a traceable explanation and score
breakdown.

### Phase 5 --- Streamlit UI

**Tasks** - Build Analyse page. - Add result components. - Add History
page. - Add Model Insights page. - Apply the selected theme. - Add input
and error states.

**Done when:** A user can complete the end-to-end workflow from the
browser interface.

### Phase 6 --- Persistence and quality

**Tasks** - Implement SQLite schema and repository functions. - Add
history deletion. - Add integration tests. - Add input length limits. -
Review privacy and safe URL handling. - Test on a clean environment.

**Done when:** History behaves reliably and the application handles
expected failure cases.

### Phase 7 --- Portfolio release

**Tasks** - Write a strong README. - Include architecture diagram. -
Include dataset provenance. - Publish evaluation results honestly. - Add
screenshots or a short demo. - Add limitations and future work. - Tag a
versioned release.

**Done when:** Another developer can understand, install, run, and
evaluate the project from the repository instructions.

------------------------------------------------------------------------

## 17. Testing strategy

### Unit tests

-   Text preprocessing.
-   Model loading and prediction output.
-   URL extraction and parsing.
-   Each URL heuristic.
-   Risk aggregation.
-   Missing URL behaviour.
-   Phrase matching and explanation output.
-   SQLite insert, read, delete, and clear.

### Integration tests

-   Text-only message.
-   Message with one URL.
-   Message with multiple URLs.
-   Empty message.
-   Very long message.
-   Malformed URL.
-   Model artefact missing.
-   Database unavailable.

### Manual acceptance tests

-   Paste a legitimate delivery notification.
-   Paste a generic promotional message.
-   Paste a prize / urgency / account-verification example.
-   Paste a message with no URL.
-   Paste a message with a shortened URL.
-   Confirm that the interface explains why a result was produced.
-   Confirm that the app never opens the supplied URL.

Use a labelled test set for evaluation. Hand-authored examples are
useful for smoke tests but are not a substitute for a representative
held-out test set.

------------------------------------------------------------------------

## 18. Security, privacy, and responsible-use requirements

-   Do not automatically visit, preview, or download submitted URLs.
-   Do not execute user-provided content.
-   Use parameterised SQL.
-   Set a reasonable maximum input size.
-   Escape content before rendering it.
-   Avoid exposing raw stack traces in the UI.
-   Keep local data storage transparent and deletable.
-   Do not collect or transmit pasted messages to third parties.
-   Do not claim a low-risk result means a message is safe.
-   State that model performance depends on training data and may
    degrade on new scam patterns.
-   Include a visible warning not to paste passwords, OTPs, PINs, or
    other secrets.
-   Keep dataset licensing and attribution in the repository.

------------------------------------------------------------------------

## 19. Deployment plan

### First release

Run locally:

``` bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
pip install -r requirements.txt
streamlit run app.py
```

### Optional public demo

A later release can be deployed to a Streamlit-compatible hosting
platform. Before doing so: - Confirm the dataset and model artefacts can
legally be distributed. - Do not expose local development data. - Avoid
persistent storage assumptions on ephemeral hosting. - Add resource
limits and input limits. - Make privacy behaviour explicit. - Do not
imply the demo is suitable for production security decisions.

------------------------------------------------------------------------

## 20. Dependencies

Start with a small `requirements.txt` and pin tested versions after the
environment is verified.

``` text
streamlit
pandas
numpy
scikit-learn
joblib
tldextract
matplotlib
pytest
ruff
```

Use Python's built-in `sqlite3`, `re`, `json`, and `urllib.parse`; they
do not need separate installation. Add Plotly only if interactive charts
provide real value.

------------------------------------------------------------------------

## 21. README and portfolio presentation

The public repository should include:

1.  **Problem:** Phishing and scam messages use urgency, impersonation,
    and deceptive links.
2.  **Solution:** A local explainable ML system combining text
    classification and URL heuristics.
3.  **What makes it interesting:** The model is trained and evaluated by
    the developer; the app exposes evidence rather than returning only a
    label.
4.  **Architecture:** Diagram of the inference pipeline.
5.  **Dataset:** Source, licence, label definitions, and limitations.
6.  **Evaluation:** Test-set metrics and confusion matrix.
7.  **Screenshots:** Input, result, URL evidence, and model insights.
8.  **Run locally:** Clear setup steps.
9.  **Limitations:** No classifier can guarantee safety; unseen attacks
    and dataset bias remain.
10. **Roadmap:** Batch analysis, improved datasets, calibration, and
    feedback-driven evaluation.

### Suggested portfolio description

**PhishLens --- Explainable AI Threat Detection**

Built a local machine-learning application that classifies suspicious
messages using a Scikit-learn TF-IDF + Logistic Regression pipeline,
inspects URLs with transparent heuristics, and presents evidence-backed
risk explanations. Evaluated the model using a held-out dataset and
standard classification metrics, with SQLite-powered local analysis
history.

Only publish performance numbers after running the final evaluation.
Never invent accuracy or claim production-grade detection.

------------------------------------------------------------------------

## 22. Definition of done

The MVP is complete when all of the following are true:

-   [ ] Dataset source, licence, labels, and limitations are documented.
-   [ ] Train / validation / test split is reproducible and
    leakage-aware.
-   [ ] TF-IDF + Logistic Regression model is trained locally.
-   [ ] Evaluation report includes precision, recall, F1, confusion
    matrix, and PR-AUC or an explanation for omission.
-   [ ] Prediction service works independently of the UI.
-   [ ] URL inspector works without visiting submitted URLs.
-   [ ] Combined risk score is documented and tested.
-   [ ] Explanations distinguish model evidence from heuristic evidence.
-   [ ] Streamlit interface supports end-to-end analysis.
-   [ ] SQLite history can be viewed and deleted.
-   [ ] Tests pass.
-   [ ] README explains installation, evaluation, limitations, and safe
    use.
-   [ ] No API key or paid external inference service is required.

------------------------------------------------------------------------

## 23. Recommended build order

Build the project in this order and resist polishing the interface too
early:

1.  Dataset provenance and label validation.
2.  Reproducible baseline model.
3.  Honest evaluation report.
4.  Independent prediction function.
5.  URL inspector.
6.  Risk scoring and explanation logic.
7.  Streamlit interface.
8.  SQLite history.
9.  Tests, documentation, and portfolio presentation.

**The strongest version of this project is not the one with the most
features. It is the one that demonstrates sound dataset handling, a
defensible evaluation, transparent explanations, safe URL handling, and
a polished end-to-end experience.**
