"""Put the repo root on sys.path so ``intelligence.*`` imports work from any cwd."""

import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "intelligence").is_dir())
for path in (ROOT, ROOT / "recommendation-engine"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
