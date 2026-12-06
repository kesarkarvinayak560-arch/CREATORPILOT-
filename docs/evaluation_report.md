# Evaluation report

## ML models (YouNiverse backtest)

Source: `ml-engine/reports/youniverse_training_full.md`.

| Model | Metric | Prior | Trained | Saved |
|---|---|---|---|---|
| performance_model | MAE / Spearman | 1.359 / 0.057 | 1.354 / 0.106 | no |
| demand_model | MAE / AUC | 0.499 / 0.498 | 0.500 / 0.507 | no |
| suitability_model | MAE / AUC | 0.489 / 0.548 | 0.481 / 0.609 | yes |

Rule: a model replaces its prior only if it passes leakage checks and beats
the prior on held-out creators and later videos.

## Rule-based modules

Covered by unit tests in each module (`intelligence/*/tests`,
`recommendation-engine/tests`) and the cross-module suites in `tests/`. They
check behaviour on known inputs (e.g. a question hook scores higher than a
greeting; a 40 s intro is flagged with a fix at the right timestamp).

## What is not validated yet

- The 0-100 video "potential" score has no backtest against real outcomes yet;
  it is presented as potential, with its breakdown, never as a prediction.
- Predicted drop-off has not been compared with real retention curves.
- Transcription and analysis quality for Hinglish and regional languages.

These are tracked by `outcomes` and `model_evaluation_runs`: every prediction
is stored with its features so it can be scored once real numbers arrive.
