# suitability_model

- **Predicts:** probability a video beats the creator's own baseline (`beat_baseline`).
- **Version:** 0.3.0-youniverse (registry: `ml-engine/artifacts/registry/suitability_model/`).
- **Data:** YouNiverse, 427,280 training rows / 238,494 test rows, split by creator and time.
- **Result:** AUC 0.609 vs 0.548 for the expert prior; MAE 0.481 vs 0.489. Saved because it beat the prior and passed leakage checks.
- **Use:** one input to idea ranking. Shown as a signal, never as a promise.
- **Limits:** trained on 2014-2019 English-heavy channels; weaker for Hinglish and regional-language creators. Re-validate on recent data before raising its weight.
