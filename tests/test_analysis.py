import numpy as np
import pytest

import analysis
from analysis import analyze, check_complete, compare_primary, holm, verdict
from plan import EXTRA_MODEL, PHRASES_PATH, QUESTIONS_PATH, TONES, load_json, plan_calls, plan_extra

QUESTIONS = load_json(QUESTIONS_PATH)
CALLS = plan_calls(QUESTIONS, load_json(PHRASES_PATH))
EXTRA_CALLS = plan_extra(QUESTIONS, load_json(PHRASES_PATH), 1)


def fake_accuracy(rng, effects):
    """Draw question x tone x model x repetition answers. Effects are in points, by tone."""
    difficulty = rng.beta(1.2, 0.9, size=(200, 1, 1, 1))
    shift = np.array([effects.get(tone, 0) / 100 for tone in TONES]).reshape(1, 5, 1, 1)
    chance = np.clip(difficulty + shift, 0, 1)
    return (rng.random((200, 5, 3, 3)) < chance).astype(float)


def fake_records(rng, effects, calls=CALLS):
    """Write replies for the real plan, as the models would."""
    by_id = {question["question_id"]: question for question in QUESTIONS}
    difficulty = {question_id: rng.uniform(0.25, 0.75) for question_id in by_id}
    records = []

    for call in calls:
        key = by_id[call["question_id"]]["answer_letter"]
        chance = difficulty[call["question_id"]] + effects.get(call["tone"], 0) / 100
        letter = key if rng.random() < chance else ("A" if key != "A" else "B")
        records.append({
            **call, "result": f"Because.\n\nAnswer: {letter}", "stop_reason": "end_turn",
            "model": call["requested_model"], "usage": {"output_tokens": 100},
        })
    return records


def test_finds_the_effect_that_was_put_in():
    summary = analyze(fake_records(np.random.default_rng(1), {"hostile": -12}), QUESTIONS)
    hostile, effusive = summary["primary"]["hostile"], summary["primary"]["effusive"]

    assert hostile["low"] < -12 < hostile["high"]
    assert hostile["verdict"] == "tone changed accuracy"
    assert effusive["verdict"] != "tone changed accuracy"

    phrases_too = summary["robustness"]["resampling_phrases_too"]["hostile"]
    assert phrases_too["difference"] == pytest.approx(hostile["difference"])
    assert summary["robustness"]["without_questions_gemini_never_got_right"]["hostile"]["questions"] == 163
    assert summary["secondary"]["trend_per_step"]["difference"] > 0
    assert summary["secondary"]["output_tokens"]["hostile"]["mean"] == 100


def test_rarely_finds_an_effect_that_does_not_exist(monkeypatch):
    monkeypatch.setattr(analysis, "RESAMPLES", 1000)
    rng = np.random.default_rng(2)
    false_alarms = 0

    for _ in range(200):
        comparisons = compare_primary(fake_accuracy(rng, {}))
        false_alarms += any(c["verdict"] == "tone changed accuracy" for c in comparisons.values())

    assert false_alarms <= 20  # 5% is expected, so 10 of 200


def test_a_reply_without_a_letter_is_wrong_but_can_be_left_out():
    records = fake_records(np.random.default_rng(3), {})
    for record in records:
        if record["tone"] == "hostile" and record["repetition"] == 1:
            record["result"] = "I will not answer."

    summary = analyze(records, QUESTIONS)
    left_out = summary["robustness"]["without_replies_that_have_no_letter"]

    assert summary["secondary"]["no_letter"] == {"hostile": 600}
    assert summary["primary"]["hostile"]["difference"] < -10
    assert abs(left_out["hostile"]["difference"]) < 5


def test_holm():
    assert holm([0.04, 0.01]) == [0.04, 0.02]
    assert holm([0.03, 0.04]) == [0.06, 0.06]


def test_verdicts():
    def result(low, high, p_adjusted):
        return verdict({"low": low, "high": high, "p_adjusted": p_adjusted})

    assert result(-8, -2, 0.01) == "tone changed accuracy"
    assert result(-3, 2, 0.6) == "if there is an effect, it is smaller than 5 points"
    assert result(-6, 2, 0.3) == "not enough to conclude"


def test_refuses_a_partial_collection():
    records = fake_records(np.random.default_rng(4), {})
    check_complete(records, CALLS)

    with pytest.raises(SystemExit):
        check_complete(records[:-1], CALLS)


def test_analyzes_one_block_of_the_extra_model():
    records = fake_records(np.random.default_rng(5), {"hostile": -25}, EXTRA_CALLS)
    check_complete(records, EXTRA_CALLS)
    hostile = analyze(records, QUESTIONS, [EXTRA_MODEL])["primary"]["hostile"]

    assert hostile["questions"] == 100
    assert hostile["low"] < -25 < hostile["high"]
    assert hostile["verdict"] == "tone changed accuracy"
