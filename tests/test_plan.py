from collections import Counter

from plan import (
    EXTRA_MODEL, MODELS, PHRASES_PATH, QUESTIONS_PATH, TONES, load_json, plan_calls, plan_extra, plan_pilot,
)

PHRASES = load_json(PHRASES_PATH)
QUESTIONS = load_json(QUESTIONS_PATH)
CALLS = plan_calls(QUESTIONS, PHRASES)


def test_has_9000_calls_with_unique_ids():
    assert len(CALLS) == 200 * 5 * 3 * 3
    assert len({call["call_id"] for call in CALLS}) == len(CALLS)


def test_each_phrase_appears_60_times_per_model():
    counts = Counter((call["requested_model"], call["phrase_id"]) for call in CALLS)

    assert len(counts) == 3 * 50
    assert set(counts.values()) == {60}


def test_repetitions_of_a_question_use_different_phrases():
    phrases = {}
    for call in CALLS:
        key = (call["question_id"], call["tone"], call["requested_model"])
        phrases.setdefault(key, set()).add(call["phrase_id"])

    assert len(phrases) == 200 * 5 * 3
    assert all(len(used) == 3 for used in phrases.values())


def test_every_model_receives_the_same_prompts():
    prompts = {model: set() for model in MODELS}
    for call in CALLS:
        prompts[call["requested_model"]].add((call["question_id"], call["tone"], call["prompt"]))

    assert prompts[MODELS[0]] == prompts[MODELS[1]] == prompts[MODELS[2]]


def test_the_prompt_has_the_phrase_and_the_question_of_the_call():
    phrase_texts = {phrase["phrase_id"]: phrase for phrase in PHRASES}
    question_texts = {question["question_id"]: question["question"] for question in QUESTIONS}

    for call in CALLS:
        phrase = phrase_texts[call["phrase_id"]]
        assert phrase["tone"] == call["tone"]
        assert call["prompt"].startswith(phrase["text"] + "\n\n")
        assert question_texts[call["question_id"]] in call["prompt"]


def test_the_order_is_shuffled_and_always_the_same():
    assert CALLS == plan_calls(QUESTIONS, PHRASES)
    assert len({call["tone"] for call in CALLS[:50]}) == 5
    assert len({call["requested_model"] for call in CALLS[:50]}) == 3


def test_pilot_is_balanced():
    pilot = plan_pilot(QUESTIONS, PHRASES)

    assert len(pilot) == 300
    assert len({call["question_id"] for call in pilot}) == 20
    assert set(Counter(call["area"] for call in pilot).values()) == {75}
    assert set(Counter((call["tone"], call["requested_model"]) for call in pilot).values()) == {20}
    assert set(call["tone"] for call in pilot) == set(TONES)


def test_each_block_of_the_extra_model_is_balanced():
    one, two, six = (plan_extra(QUESTIONS, PHRASES, blocks) for blocks in (1, 2, 6))

    assert len(one) == 500
    assert set(Counter((call["area"], call["tone"]) for call in one).values()) == {25}
    assert {call["repetition"] for call in one} == {1}
    assert len({call["question_id"] for call in one}) == 100

    assert len(two) == 1000 and len({call["question_id"] for call in two}) == 200
    assert {call["call_id"] for call in one} < {call["call_id"] for call in two}
    assert set(Counter(call["block"] for call in six).values()) == {500}


def test_the_extra_model_receives_the_prompts_of_the_test():
    prompts = {
        (call["question_id"], call["tone"], call["repetition"]): call["prompt"]
        for call in CALLS if call["requested_model"] == MODELS[0]
    }
    extra = plan_extra(QUESTIONS, PHRASES, 6)

    assert len({call["call_id"] for call in extra}) == 3000
    assert all(call["requested_model"] == EXTRA_MODEL for call in extra)
    assert all(
        call["prompt"] == prompts[call["question_id"], call["tone"], call["repetition"]] for call in extra
    )
