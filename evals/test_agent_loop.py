"""The agent loop with a scripted fake model (no API key, no cost) and the real MCP server.

Checks the plumbing: tool calls go over MCP, results come back to the model, writes are refused,
tool caveats are collected, and the final JSON is parsed.
"""
import json
from types import SimpleNamespace as NS

from fizz import agent

FINAL = {
    "answerable": "yes", "premise_check": "ok", "answer": "UK CAC was £41.96.",
    "figures": [{"label": "UK CAC", "value": 41.96, "unit": "GBP", "period": "Sep 2026", "market": "UK"}],
    "method": "get_metric cac", "notes_used": ["metric-definitions.md"], "caveats": [],
}


class FakeMessages:
    def __init__(self):
        self.calls = []

    async def create(self, **kw):
        self.calls.append(kw)
        n = len(self.calls)
        usage = NS(input_tokens=100, output_tokens=50, cache_creation_input_tokens=0, cache_read_input_tokens=0)
        if n == 1:   # two tool calls in one turn: a metric and a write attempt
            content = [
                NS(type="tool_use", id="t1", name="get_metric",
                   input={"metric": "cac", "market": "UK", "start": "2026-09", "end": "2026-09"}),
                NS(type="tool_use", id="t2", name="run_sql", input={"sql": "DELETE FROM orders"}),
            ]
            return NS(stop_reason="tool_use", content=content, usage=usage)
        return NS(stop_reason="end_turn", content=[NS(type="text", text=json.dumps(FINAL))], usage=usage)


def test_loop(monkeypatch):
    fake = FakeMessages()
    monkeypatch.setattr(agent.anthropic, "AsyncAnthropic", lambda: NS(beta=NS(messages=fake)))
    a = agent.ask("What was UK CAC in September 2026?")
    assert a.error is None and a.data["figures"][0]["value"] == 41.96
    assert [s.tool for s in a.steps] == ["get_metric", "run_sql"]
    assert json.loads(a.steps[0].output)["rows"][0]["value"] == 41.96
    assert a.steps[1].is_error and "Refused" in a.steps[1].output
    assert any("8 Sep" in c for c in a.tool_caveats)
    # second request carried both tool results back in ONE user message
    # (the loop keeps appending to the same list, so the final assistant turn now sits after it)
    results_msg = fake.calls[1]["messages"][2]
    assert results_msg["role"] == "user" and len(results_msg["content"]) == 2
    # request shape: rules + notes in a cached system block, structured output, effort set
    first = fake.calls[0]
    assert "metric-definitions.md" in first["system"][0]["text"]
    assert first["output_config"]["format"]["type"] == "json_schema"
    assert {t["name"] for t in first["tools"]} == {"describe_data", "search_notes", "get_metric", "run_sql"}
    assert "UK CAC was" in a.to_markdown()
