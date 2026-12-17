# PhishLens — Phase 3: False-Positive Analysis

## Investigated Messages
1. **Legitimate Bank Notification:** `"Your A/c XX1234 is debited by INR 450.00 on 17-12-26 at Coffee Day. Avl Bal INR 12,400."`
   - **UCI-only LR prob:** `0.4060` (flagged at `0.40` threshold)
   - **Expanded LR prob:** `0.3961` (below `0.40` and `0.50`)
2. **Legitimate Delivery Notification:** `"Your Amazon order #402-1234567 will be delivered today between 2 PM and 5 PM."`
   - **UCI-only LR prob:** `0.6695`
   - **Expanded LR prob:** `0.8748`

## Root Causes
- **Training Distribution:** Both datasets lack benign transactional bank/e-commerce notifications; terms like `Amazon`, `order`, and `delivered` appear predominantly in delivery-scam/smishing samples.
- **Class Weighting & Threshold:** `class_weight="balanced"` with `threshold=0.40` shifts borderline transactional vocabulary above the decision boundary.
- **No Keyword Exceptions:** Per policy, no hardcoded keyword allowlists were added. Future improvement requires adding labelled benign transactional SMS/email samples to the training corpus.
