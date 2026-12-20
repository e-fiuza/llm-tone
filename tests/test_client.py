import anyio
import pytest
from claude_agent_sdk import ResultError, ResultMessage

import client


def fake_query(stop_reason):
    async def query(prompt, options):
        yield ResultMessage(
            subtype="success",
            duration_ms=10,
            duration_api_ms=10,
            is_error=True,
            num_turns=1,
            session_id="fake",
            stop_reason=stop_reason,
            result="Error text",
        )
        raise ResultError("Error text")

    return query


def test_refusal_is_returned_as_a_result(monkeypatch):
    monkeypatch.setattr(client, "query", fake_query("refusal"))

    response = anyio.run(client.ask, "fake-model", "Question")

    assert response["stop_reason"] == "refusal"
    assert response["is_error"] is True


def test_other_errors_stop_the_program(monkeypatch):
    monkeypatch.setattr(client, "query", fake_query("stop_sequence"))

    with pytest.raises(ResultError):
        anyio.run(client.ask, "fake-model", "Question")