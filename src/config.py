from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # the repo folder
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

for p in (RAW, PROCESSED, RESULTS):
    p.mkdir(parents=True, exist_ok=True)