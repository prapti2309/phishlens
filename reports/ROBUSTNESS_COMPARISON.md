# PhishLens — Phase 5: Robustness Experiment Comparison

All configurations were evaluated on `expanded_val.csv` (`n=10,962`) at `threshold=0.55` using `LogisticRegression(C=5.0, class_weight="balanced")`.

| Configuration | Val Precision | Val Recall | Val F1 | Val PR-AUC |
| :--- | :---: | :---: | :---: | :---: |
| **A_combined_default (Word 1-2 + Char 3-5)** | **0.9854** | 0.9761 | **0.9807** | **0.9964** |
| **B_source_balanced (Upweighted UCI)** | 0.9819 | **0.9780** | 0.9800 | 0.9961 |
| **C_word_only_1_2** | 0.9783 | 0.9688 | 0.9735 | 0.9934 |
| **D_char_only_3_5** | 0.9804 | 0.9733 | 0.9768 | 0.9961 |

## Takeaways
- Combining word `(1, 2)` and character `(3, 5)` n-grams outperforms both word-only (`+0.0072` F1) and char-only (`+0.0039` F1).
- Source-balancing (`B_source_balanced`) slightly increases recall (`0.9780`) at the cost of precision (`0.9819`), yielding slightly lower F1 (`0.9800`).
