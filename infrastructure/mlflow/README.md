# MLflow (optional)

Tracks M2 training runs (`ml-engine/src/training`) when `MLFLOW_TRACKING_URI`
is set. The model registry used by the app stays in
`ml-engine/artifacts/registry`; MLflow is for comparing experiments.

```sh
docker compose -f infrastructure/mlflow/compose.yml up -d
export MLFLOW_TRACKING_URI=http://localhost:5000
```
