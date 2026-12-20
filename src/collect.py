"""Run the pilot or the test. Run it again to resume.

uv run src/collect.py pilot
uv run src/collect.py test                                      all three models
uv run src/collect.py test claude-haiku-5-5 claude-sonnet-5-5   only these models
"""
import sys

import anyio

from client import ask
from plan import MODELS, PHRASES_PATH, QUESTIONS_PATH, ROOT, load_json, plan_calls, plan_pilot
from runner import run_calls

PLANS = {"pilot": plan_pilot, "test": plan_calls}
MAX_PARALLEL = 8

if __name__ == "__main__":
    stage, *models = sys.argv[1:] or [None]
    if stage not in PLANS or not set(models) <= set(MODELS):
        sys.exit(__doc__)

    calls = PLANS[stage](load_json(QUESTIONS_PATH), load_json(PHRASES_PATH))
    if models:
        calls = [call for call in calls if call["requested_model"] in models]

    path = ROOT / f"data/results/{stage}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    anyio.run(run_calls, calls, path, ask, MAX_PARALLEL)
    print(f"{stage}: all {len(calls)} calls are in {path}")
