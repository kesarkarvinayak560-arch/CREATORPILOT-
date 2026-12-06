# retention_model

- **Predicts:** where viewers are likely to drop off, from content patterns (slow intro, tangents, static stretches, missing payoff).
- **Version in use:** 0.1.0-prior.
- **Label:** always `predicted`. Replaced by real retention curves when a creator connects YouTube Analytics.
- **Validation plan:** compare predicted risk segments with real curves from consenting creators (`live_accuracy.py`).
