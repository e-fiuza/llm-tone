"""Run the pilot, the test or the extra model. Run it again to resume.

uv run src/collect.py pilot
uv run src/collect.py test
uv run src/collect.py extra 1    the first block of 500 calls of the extra model
uv run src/collect.py extra 2    the first two blocks, and so on up to 6
"""
import sys

import anyio

from client import ask
from plan import PHRASES_PATH, QUESTIONS_PATH, ROOT, load_json, plan_calls, plan_extra, plan_pilot
from runner import run_calls

MAX_PARALLEL = 8

if __name__ == "__main__":
    questions, phrases = load_json(QUESTIONS_PATH), load_json(PHRASES_PATH)

    match sys.argv[1:]:
        case ["pilot"]:
            calls = plan_pilot(questions, phrases)
        case ["test"]:
            calls = plan_calls(questions, phrases)
        case ["extra", blocks] if blocks in list("123456"):
            calls = plan_extra(questions, phrases, int(blocks))
        case _:
            sys.exit(__doc__)

    path = ROOT / f"data/results/{sys.argv[1]}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    anyio.run(run_calls, calls, path, ask, MAX_PARALLEL)
    print(f"{sys.argv[1]}: all {len(calls)} calls are in {path}")
