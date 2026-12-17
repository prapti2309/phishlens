# PhishLens — Phase 4: Cross-Source Validation

## Cross-Source Generalisation Results

| Experiment | Train Samples | Eval Samples | Accuracy | Precision | Recall | F1-Score | ROC-AUC | PR-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Train UCI → Eval Smishing** | 3,610 | 10,188 | 0.8130 | 0.9546 | 0.5655 | 0.7103 | 0.9685 | 0.9450 |
| **Train Smishing → Eval UCI** | 47,544 | 774 | 0.9884 | 0.9400 | 0.9691 | 0.9543 | 0.9978 | 0.9841 |

## Key Findings
- **UCI-only model limitation confirmed:** Training only on UCI (`3,610` samples) achieves only `56.55%` recall (`0.7103` F1) on the newer `Smishing_Dataset` test split, missing ~43.5% of smishing lures.
- **Smishing-to-UCI transfer:** Training on `Smishing_Dataset` generalises strongly to UCI (`95.43%` F1, `99.78%` ROC-AUC).
- **Combined Source-Aware Evaluation:** Combining both sources (`73,078` deduplicated samples) yields strong performance across both distributions (`98.07%` val F1 at `threshold=0.55`).
