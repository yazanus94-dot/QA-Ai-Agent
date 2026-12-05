import pytest
import requests

import agent
import requirement_analyzer as ra


class FakeResponse:
    def __init__(self, payload=None, status_code=200):
        self._payload = payload or {}
        self.status_code = status_code
        self.text = "do-not-leak-this-body"

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(response=self)

    def json(self):
        return self._payload


def _raise(exc):
    def _post(*args, **kwargs):
        raise exc

    return _post


def test_generate_batch_rejects_empty_response(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", lambda *a, **k: FakeResponse({"response": ""}))
    with pytest.raises(ValueError, match="empty response"):
        agent.generate_batch("story", "instructions", 10)


def test_generate_batch_rejects_invalid_json(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", lambda *a, **k: FakeResponse({"response": "not-json"}))
    with pytest.raises(ValueError, match="invalid JSON"):
        agent.generate_batch("story", "instructions", 10)


def test_generate_batch_rejects_truncated_output(monkeypatch):
    monkeypatch.setattr(
        agent.requests,
        "post",
        lambda *a, **k: FakeResponse({"response": "{}", "done_reason": "length"}),
    )
    with pytest.raises(ValueError, match="token limit"):
        agent.generate_batch("story", "instructions", 10)


def test_generate_batch_requires_test_cases_list(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", lambda *a, **k: FakeResponse({"response": "{}"}))
    with pytest.raises(ValueError, match="test_cases list"):
        agent.generate_batch("story", "instructions", 10)


def test_generate_batch_returns_parsed_payload(monkeypatch):
    monkeypatch.setattr(
        agent.requests,
        "post",
        lambda *a, **k: FakeResponse({"response": '{"test_cases": [{"scenario": "one"}]}'}),
    )
    result = agent.generate_batch("story", "instructions", 10)
    assert result["test_cases"][0]["scenario"] == "one"


def test_generate_test_cases_wraps_timeout(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", _raise(requests.exceptions.Timeout()))
    with pytest.raises(RuntimeError, match="timed out"):
        agent.generate_test_cases("a valid story")


def test_generate_test_cases_does_not_leak_http_body(monkeypatch):
    monkeypatch.setattr(agent.requests, "post", lambda *a, **k: FakeResponse(status_code=500))
    with pytest.raises(RuntimeError, match="HTTP 500") as excinfo:
        agent.generate_test_cases("a valid story")
    assert "do-not-leak-this-body" not in str(excinfo.value)


def test_generate_test_cases_rejects_oversized_input():
    with pytest.raises(ValueError, match="too long"):
        agent.generate_test_cases("x" * (agent.MAX_REQUIREMENT_CHARS + 1))


def test_call_ollama_wraps_timeout(monkeypatch):
    monkeypatch.setattr(ra.requests, "post", _raise(requests.exceptions.Timeout()))
    with pytest.raises(RuntimeError, match="timed out"):
        ra.call_ollama("prompt", num_predict=10)


def test_call_ollama_does_not_leak_http_body(monkeypatch):
    monkeypatch.setattr(ra.requests, "post", lambda *a, **k: FakeResponse(status_code=503))
    with pytest.raises(RuntimeError, match="HTTP 503") as excinfo:
        ra.call_ollama("prompt", num_predict=10)
    assert "do-not-leak-this-body" not in str(excinfo.value)


def test_call_ollama_rejects_empty_and_invalid_json(monkeypatch):
    monkeypatch.setattr(ra.requests, "post", lambda *a, **k: FakeResponse({"response": ""}))
    with pytest.raises(ValueError, match="empty response"):
        ra.call_ollama("prompt", num_predict=10)

    monkeypatch.setattr(ra.requests, "post", lambda *a, **k: FakeResponse({"response": "not-json"}))
    with pytest.raises(ValueError, match="invalid JSON"):
        ra.call_ollama("prompt", num_predict=10)


def test_analyze_requirement_rejects_oversized_input():
    with pytest.raises(ValueError, match="too long"):
        ra.analyze_requirement("x" * (ra.MAX_REQUIREMENT_CHARS + 1))


def test_analyze_clarification_rejects_oversized_response():
    with pytest.raises(ValueError, match="Clarification response is too long"):
        ra.analyze_clarification("story", {}, "x" * (ra.MAX_CLARIFICATION_CHARS + 1))
