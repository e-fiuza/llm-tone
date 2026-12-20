import json
import random
from pathlib import Path

from prompt import build_prompt

ROOT = Path(__file__).resolve().parents[1]
PHRASES_PATH = ROOT / "data/phrases/final.json"
QUESTIONS_PATH = ROOT / "data/questions/final.json"

MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
TONES = ["hostile", "rude", "neutral", "polite", "effusive"]
REPETITIONS = 3
PILOT_QUESTIONS_PER_AREA = 5

EXTRA_MODEL = "claude-fable-5-2"  # Not part of the test. Collected in blocks, as far as the plan allows
BLOCK_CALLS = 500
SEED = 42


def load_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def plan_calls(questions: list[dict], phrases: list[dict]) -> list[dict]:
    """Return every call of the test, in the shuffled order in which they run."""
    rng = random.Random(SEED)
    calls = []

    for tone in TONES:
        tone_phrases = [phrase for phrase in phrases if phrase["tone"] == tone]
        shuffled = rng.sample(questions, len(questions))

        for position, question in enumerate(shuffled):
            for repetition in range(1, REPETITIONS + 1):
                # Moving one phrase ahead per repetition never repeats a phrase in a
                # question, and uses every phrase the same number of times
                phrase = tone_phrases[(position + repetition) % len(tone_phrases)]
                prompt = build_prompt(phrase["text"], question["question"], question["options"])

                for model in MODELS:
                    calls.append({
                        "call_id": f"{question['question_id']}__{tone}__{model}__r{repetition}",
                        "question_id": question["question_id"],
                        "area": question["area"],
                        "tone": tone,
                        "phrase_id": phrase["phrase_id"],
                        "repetition": repetition,
                        "requested_model": model,
                        "prompt": prompt,
                    })

    rng.shuffle(calls)
    return calls


def plan_pilot(questions: list[dict], phrases: list[dict]) -> list[dict]:
    """Return the first repetition of 5 random questions per area."""
    rng = random.Random(SEED)
    chosen = set()

    for area in sorted({question["area"] for question in questions}):
        ids = [question["question_id"] for question in questions if question["area"] == area]
        chosen.update(rng.sample(ids, PILOT_QUESTIONS_PER_AREA))

    return [
        call for call in plan_calls(questions, phrases)
        if call["question_id"] in chosen and call["repetition"] == 1
    ]


def plan_extra(questions: list[dict], phrases: list[dict], blocks: int) -> list[dict]:
    """Return the calls of the extra model for its first blocks of 500 calls.

    Block 1 is the first repetition of half of the questions of each area, and block 2 is
    the other half. Blocks 3 and 4 are the second repetition, and blocks 5 and 6 the third.
    The prompts are the ones the other models receive.
    """
    rng = random.Random(SEED)
    first_half = set()

    for area in sorted({question["area"] for question in questions}):
        ids = [question["question_id"] for question in questions if question["area"] == area]
        first_half.update(rng.sample(ids, len(ids) // 2))

    calls = []
    for call in plan_calls(questions, phrases):
        block = 2 * call["repetition"] - (call["question_id"] in first_half)

        if call["requested_model"] == MODELS[0] and block <= blocks:
            calls.append({
                **call,
                "call_id": call["call_id"].replace(MODELS[0], EXTRA_MODEL),
                "requested_model": EXTRA_MODEL,
                "block": block,
            })
    return calls
