# Dataset sources

| Dataset | Size | Used for | Licence / notes |
|---|---|---|---|
| YouNiverse (Ribeiro & West, ICWSM 2021) | 665,774 videos from 5,929 channels, 2014-2019 (subset used) | Training and backtesting M2 models: performance, demand, suitability | Research dataset (CC BY 4.0). Metadata and time series only, no video files. Data card: `ml-engine/data/data_cards/youniverse.md`. |
| Public channel snapshots (YouTube Data API) | Collected per creator | Creator baselines, competitor benchmarks | Subject to YouTube API terms; kept up to 30 days. |
| Creator's own Analytics (opt-in) | Per creator | Replacing predicted retention with real curves; calibrating CTR expectations | Only with consent; deleted on erase. |
| Synthetic fixtures | Small | Tests and demos | Written by the team (`tests/fixtures`, `shared/contracts/fixtures`). |

Splits are by creator and time (`ml-engine/src/datasets/split_by_creator_time.py`):
train on earlier videos, test on later videos and on held-out channels, so no
creator's future leaks into training. Leakage checks run before any model is saved.
