# performance_model

- **Predicts:** log2 ratio of a video's views to the creator's median.
- **Version in use:** 0.1.0-prior (expert weights, no learned correction).
- **Why not trained:** on YouNiverse the trained model reached Spearman 0.106 vs 0.057 for the prior, but MAE barely moved (1.354 vs 1.359) and it did not meet the save rule.
- **Use:** internal; not shown to creators as a number until it is validated.
- **Next:** add per-creator baselines and packaging features, then backtest again.
