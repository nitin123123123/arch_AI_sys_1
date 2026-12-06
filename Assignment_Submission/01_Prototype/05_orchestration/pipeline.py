"""Minimal runnable prototype for the assigned AI L&D architecture."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def run():
    cases = json.loads((ROOT / "01_Prototype/01_ingestion/synthetic_cases.json").read_text(encoding="utf-8"))
    quality = json.loads((ROOT / "01_Prototype/02_quality/quality_results.json").read_text(encoding="utf-8"))
    features = json.loads((ROOT / "01_Prototype/03_features/feature_store_snapshot.json").read_text(encoding="utf-8"))
    plans = json.loads((ROOT / "01_Prototype/04_plan_engine/sample_outputs.json").read_text(encoding="utf-8"))
    print("Orchestrator: ingestion -> quality -> feature store -> plan/rubric -> schedule")
    print(json.dumps({"quality": quality, "feature_count": len(features), "plans_generated": len(plans)}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(run())
