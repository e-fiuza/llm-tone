"""Analyze the test, or the extra model. It only runs when the responses are complete.

uv run src/analysis.py
uv run src/analysis.py extra    after this, no more blocks of the extra model are collected
"""
import json
import sys
from collections import Counter

import numpy as np

from grading import parse_answer
from plan import (
    BLOCK_CALLS, EXTRA_MODEL, MODELS, PHRASES_PATH, QUESTIONS_PATH, REPETITIONS, ROOT, TONES,
    load_json, plan_calls, plan_extra,
)
from storage import load_records

RESPONSES_PATH = ROOT / "data/results/test.jsonl"
SUMMARY_PATH = ROOT / "data/results/summary.json"
EXTRA_RESPONSES_PATH = ROOT / "data/results/extra.jsonl"
EXTRA_SUMMARY_PATH = ROOT / "data/results/extra_summary.json"

PRIMARY_TONES = ["hostile", "effusive"]  # Each one is compared with neutral
NEUTRAL = TONES.index("neutral")
MARGIN = 5  # Percentage points
RESAMPLES = 10_000
SEED = 42


def to_array(records: list[dict], values: list[float], question_ids: list[str],
             models: list[str] = MODELS) -> np.ndarray:
    """Arrange one value per call as question x tone x model x repetition. Gaps are left empty."""
    rows = {question_id: row for row, question_id in enumerate(question_ids)}
    array = np.full((len(rows), len(TONES), len(models), REPETITIONS), np.nan)

    for record, value in zip(records, values):
        if record["question_id"] in rows:
            array[
                rows[record["question_id"]],
                TONES.index(record["tone"]),
                models.index(record["requested_model"]),
                record["repetition"] - 1,
            ] = value
    return array


def tone_means(array: np.ndarray) -> np.ndarray:
    """Return the mean of each question in each tone. A question with a gap in any tone is left out."""
    counts = np.sum(~np.isnan(array), axis=(2, 3))
    means = np.nansum(array, axis=(2, 3)) / np.where(counts == 0, np.nan, counts)
    return means[~np.isnan(means).any(axis=1)]


def interval(per_question: np.ndarray) -> dict:
    """Return the mean and its 95% interval, resampling questions."""
    rng = np.random.default_rng(SEED)
    n = len(per_question)
    means = [per_question[rng.integers(n, size=n)].mean() for _ in range(RESAMPLES)]
    low, high = np.percentile(means, [2.5, 97.5])
    return {"difference": float(per_question.mean()), "low": float(low), "high": float(high)}


def p_value(per_question: np.ndarray) -> float:
    """Return how often a mean this far from zero appears when the sign of each question is random."""
    rng = np.random.default_rng(SEED)
    observed = abs(per_question.mean())
    signs = rng.choice([-1, 1], size=(RESAMPLES, len(per_question)))
    means = np.abs((signs * per_question).mean(axis=1))
    return float((1 + np.sum(means >= observed - 1e-12)) / (1 + RESAMPLES))


def holm(p_values: list[float]) -> list[float]:
    """Correct the p-values for having made more than one comparison."""
    adjusted = [0.0] * len(p_values)
    highest = 0.0

    for rank, index in enumerate(np.argsort(p_values)):
        highest = max(highest, min(1.0, p_values[index] * (len(p_values) - rank)))
        adjusted[index] = highest
    return adjusted


def verdict(comparison: dict) -> str:
    if comparison["p_adjusted"] < 0.05:
        return "tone changed accuracy"
    if -MARGIN < comparison["low"] <= 0 <= comparison["high"] < MARGIN:
        return f"if there is an effect, it is smaller than {MARGIN} points"
    return "not enough to conclude"


def compare_primary(correct: np.ndarray) -> dict:
    means = tone_means(correct) * 100
    differences = [means[:, TONES.index(tone)] - means[:, NEUTRAL] for tone in PRIMARY_TONES]
    adjusted = holm([p_value(difference) for difference in differences])

    comparisons = {}
    for tone, difference, p_adjusted in zip(PRIMARY_TONES, differences, adjusted):
        comparison = {**interval(difference), "p_adjusted": p_adjusted, "questions": len(difference)}
        comparisons[tone] = {**comparison, "verdict": verdict(comparison)}
    return comparisons


def compare_all(array: np.ndarray, scale: float = 100) -> dict:
    """Compare every tone with neutral, with no correction."""
    means = tone_means(array) * scale
    return {
        tone: {"mean": float(means[:, column].mean()), **interval(means[:, column] - means[:, NEUTRAL])}
        for column, tone in enumerate(TONES)
    }


def trend(correct: np.ndarray) -> dict:
    """Return the change in accuracy for each step from hostile to effusive."""
    steps = np.arange(len(TONES)) - (len(TONES) - 1) / 2
    return interval(tone_means(correct) * 100 @ steps / (steps @ steps))


def resample_phrases_too(records: list[dict], scores: list[float], tone: str) -> dict:
    """Return the interval of a tone against neutral, resampling questions and phrases."""
    rng = np.random.default_rng(SEED)
    question_ids = sorted({record["question_id"] for record in records})
    rows = {question_id: row for row, question_id in enumerate(question_ids)}
    tables = []

    for name in (tone, "neutral"):
        phrase_ids = sorted({record["phrase_id"] for record in records if record["tone"] == name})
        right = np.zeros((len(question_ids), len(phrase_ids)))
        total = np.zeros_like(right)
        for record, score in zip(records, scores):
            if record["tone"] == name:
                cell = rows[record["question_id"]], phrase_ids.index(record["phrase_id"])
                right[cell] += score
                total[cell] += 1
        tables.append((right, total))

    def accuracy(table, question_weights, phrase_weights):
        right, total = table
        return (question_weights @ right @ phrase_weights) / (question_weights @ total @ phrase_weights)

    def difference(question_weights, draw_phrases):
        tone_accuracy, neutral_accuracy = (
            accuracy(table, question_weights, draw_phrases(table[0].shape[1])) for table in tables
        )
        return 100 * (tone_accuracy - neutral_accuracy)

    n = len(question_ids)
    draws = [
        difference(rng.multinomial(n, [1 / n] * n), lambda size: rng.multinomial(size, [1 / size] * size))
        for _ in range(RESAMPLES)
    ]
    low, high = np.percentile(draws, [2.5, 97.5])
    return {"difference": float(difference(np.ones(n), np.ones)), "low": float(low), "high": float(high)}


def analyze(records: list[dict], questions: list[dict], models: list[str] = MODELS) -> dict:
    by_id = {question["question_id"]: question for question in questions}
    letters = [
        parse_answer(record["result"] or "", len(by_id[record["question_id"]]["options"]))
        for record in records
    ]
    scores = [
        float(letter == by_id[record["question_id"]]["answer_letter"])
        for record, letter in zip(records, letters)
    ]
    answered_scores = [score if letter else np.nan for score, letter in zip(scores, letters)]
    tokens = [record["usage"]["output_tokens"] for record in records]

    ids = list(by_id)
    without_zeros = [q["question_id"] for q in questions if q["gemini_correct"] > 0]
    correct = to_array(records, scores, ids, models)

    return {
        "primary": compare_primary(correct),
        "robustness": {
            "without_questions_gemini_never_got_right":
                compare_primary(to_array(records, scores, without_zeros, models)),
            "without_replies_that_have_no_letter":
                compare_primary(to_array(records, answered_scores, ids, models)),
            "resampling_phrases_too":
                {tone: resample_phrases_too(records, scores, tone) for tone in PRIMARY_TONES},
        },
        "secondary": {
            "accuracy_by_tone": compare_all(correct),
            "trend_per_step": trend(correct),
            "accuracy_by_model": {
                model: compare_all(correct[:, :, [index], :]) for index, model in enumerate(models)
            },
            "output_tokens": compare_all(to_array(records, tokens, ids, models), scale=1),
            "refusals": dict(Counter(r["tone"] for r in records if r["stop_reason"] == "refusal")),
            "no_letter": dict(Counter(r["tone"] for r, letter in zip(records, letters) if not letter)),
        },
        "exploratory": {
            area: compare_all(
                to_array(records, scores, [i for i in ids if by_id[i]["area"] == area], models)
            )
            for area in sorted({question["area"] for question in questions})
        },
    }


def check_complete(records: list[dict], calls: list[dict]) -> None:
    """Stop if the collection has not finished, so that nobody sees a partial result."""
    saved = Counter(record["call_id"] for record in records)
    if saved != Counter(call["call_id"] for call in calls):
        raise SystemExit(f"The collection is not complete: {len(saved)} of {len(calls)} calls.")

    for record in records:
        if record["model"] != record["requested_model"] and record["stop_reason"] != "refusal":
            raise SystemExit(f"{record['call_id']} was answered by {record['model']}")


if __name__ == "__main__":
    questions, phrases = load_json(QUESTIONS_PATH), load_json(PHRASES_PATH)

    if sys.argv[1:] == ["extra"]:
        records = load_records(EXTRA_RESPONSES_PATH)
        check_complete(records, plan_extra(questions, phrases, max(1, len(records) // BLOCK_CALLS)))
        summary, path = analyze(records, questions, [EXTRA_MODEL]), EXTRA_SUMMARY_PATH
    else:
        records = load_records(RESPONSES_PATH)
        check_complete(records, plan_calls(questions, phrases))
        summary, path = analyze(records, questions), SUMMARY_PATH

    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary["primary"], indent=2))
