"""The assistant: Claude + the Fizzwell MCP server, in a loop we own so every step can be shown.

ask(question) -> Answer
  1. start server.py over stdio and list its tools (MCP client)
  2. send the question with the system prompt (rules + all notes, cached)
  3. while Claude calls tools: run each over MCP, record it in the trace, return the result
  4. Claude's last message is JSON matching ANSWER_SCHEMA (structured outputs)
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import anthropic
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from . import notes

MODEL = os.environ.get("FIZZ_MODEL", "claude-opus-5-5")
EFFORT = os.environ.get("FIZZ_EFFORT", "medium")
MAX_TOOL_TURNS = int(os.environ.get("FIZZ_MAX_TOOL_TURNS", "12"))
FALLBACK_BETA = "server-side-fallback-2026-07-01"

# USD per million tokens: input, output, cache write (5 min), cache read
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 5.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 2.50, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.125, 0.01),
}

ANSWER_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["answerable", "premise_check", "answer", "figures", "method", "notes_used", "caveats"],
    "properties": {
        "answerable": {"type": "string", "enum": ["yes", "partial", "no"]},
        "premise_check": {"type": "string"},
        "answer": {"type": "string"},
        "figures": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["label", "value", "unit", "period", "market"],
                "properties": {
                    "label": {"type": "string"},
                    "value": {"type": "number"},
                    "unit": {"type": "string"},
                    "period": {"type": "string"},
                    "market": {"type": "string"},
                },
            },
        },
        "method": {"type": "string"},
        "notes_used": {"type": "array", "items": {"type": "string"}},
        "caveats": {"type": "array", "items": {"type": "string"}},
    },
}


@dataclass
class Step:
    tool: str
    input: dict
    output: str
    seconds: float
    is_error: bool = False

    def parsed(self):
        try:
            return json.loads(self.output)
        except ValueError:
            return None


@dataclass
class Answer:
    question: str
    data: dict | None
    steps: list[Step] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    cost_usd: float = 0.0
    seconds: float = 0.0
    model: str = MODEL
    error: str | None = None

    @property
    def tool_caveats(self) -> list[str]:
        """Caveats the tools attached, deduplicated: shown alongside the model's own, so none can be lost."""
        seen: list[str] = []
        for s in self.steps:
            p = s.parsed()
            if isinstance(p, dict):
                for c in p.get("caveats", []):
                    if c not in seen:
                        seen.append(c)
        return seen

    def to_markdown(self, trace: bool = True) -> str:
        if self.error:
            return f"**Error:** {self.error}"
        d = self.data
        out = [d["answer"].strip(), ""]
        tag = {"yes": "Answerable", "partial": "Partly answerable", "no": "Not answerable from this data"}[d["answerable"]]
        out.append(f"*{tag}* · premise: {d['premise_check']}")
        if d["figures"]:
            out += ["", "| Figure | Value | Period | Market |", "|---|---|---|---|"]
            for f in d["figures"]:
                out.append(f"| {f['label']} | {_fmt(f['value'], f['unit'])} | {f['period']} | {f['market']} |")
        out += ["", f"**How:** {d['method']}", f"**Notes:** {', '.join(d['notes_used']) or 'none'}"]
        if d["caveats"]:
            out += ["**Caveats:**"] + [f"- {c}" for c in d["caveats"]]
        if trace and self.steps:
            out += ["", "<details><summary>Working: tool calls</summary>", ""]
            for i, s in enumerate(self.steps, 1):
                out.append(f"{i}. `{s.tool}` {json.dumps(s.input, ensure_ascii=False)}" + (" (error)" if s.is_error else ""))
            auto = self.tool_caveats
            if auto:
                out += ["", "Data checks attached by the tools:"] + [f"- {c}" for c in auto]
            out += ["", "</details>"]
        out += ["", f"<sub>{self.model} · {len(self.steps)} tool calls · {self.seconds:.0f}s · ${self.cost_usd:.3f}</sub>"]
        return "\n".join(out)


def _fmt(v, unit: str) -> str:
    u = unit.upper()
    if u == "GBP":
        return f"£{v:,.2f}" if abs(v) < 100 else f"£{v:,.0f}"
    if u == "USD":
        return f"${v:,.2f}" if abs(v) < 100 else f"${v:,.0f}"
    if u in ("%", "PERCENT"):
        return f"{v:.1f}%"
    if u in ("RATIO", "X", "ROAS"):
        return f"{v:.2f}"
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,}"


def system_prompt(baseline: bool = False) -> str:
    if baseline:
        from .baseline_server import schema
        return (Path(__file__).with_name("baseline_prompt.md").read_text()
                .replace("{SCHEMA}", schema()).replace("{NOTES}", notes.all_notes_text()))
    return Path(__file__).with_name("prompt.md").read_text().replace("{NOTES}", notes.all_notes_text())


def _cost(model: str, u: dict) -> float:
    pin, pout, pw, pr = PRICES.get(model, PRICES["claude-opus-5-5"])
    return (u["input_tokens"] * pin + u["output_tokens"] * pout
            + u["cache_creation_input_tokens"] * pw + u["cache_read_input_tokens"] * pr) / 1e6


async def ask_async(question: str, on_step: Callable[[Step], None] | None = None,
                    model: str = MODEL, effort: str = EFFORT, baseline: bool = False) -> Answer:
    t0 = time.time()
    client = anthropic.AsyncAnthropic()
    usage = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
    answer = Answer(question, None, model=model)
    server = StdioServerParameters(command=sys.executable, args=["-m", "fizz.baseline_server" if baseline else "fizz.server"])

    try:
        async with stdio_client(server) as (read, write):
            async with ClientSession(read, write) as mcp_session:
                await mcp_session.initialize()
                mcp_tools = (await mcp_session.list_tools()).tools
                tools = [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
                         for t in mcp_tools]
                system = [{"type": "text", "text": system_prompt(baseline), "cache_control": {"type": "ephemeral"}}]
                messages: list[dict] = [{"role": "user", "content": question}]

                for turn in range(MAX_TOOL_TURNS + 1):
                    if turn == MAX_TOOL_TURNS:
                        messages.append({"role": "user", "content": "Tool budget reached. Give your final JSON answer now "
                                         "with what you have, and say in caveats what you could not check."})
                    response = await client.beta.messages.create(
                        model=model,
                        max_tokens=16000,
                        system=system,
                        tools=tools,
                        messages=messages,
                        cache_control={"type": "ephemeral"},     # also cache the growing conversation between turns
                        output_config={"effort": effort, "format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
                        betas=[FALLBACK_BETA],
                        fallbacks="default",                      # on a refusal, the API retries on a fallback model
                    )
                    for k in usage:
                        usage[k] += getattr(response.usage, k, 0) or 0

                    if response.stop_reason == "refusal":
                        answer.error = "The model declined this request."
                        break
                    if response.stop_reason == "max_tokens":
                        answer.error = "The answer was cut off (max_tokens)."
                        break

                    messages.append({"role": "assistant", "content": response.content})
                    calls = [b for b in response.content if b.type == "tool_use"]
                    if not calls:
                        text = "".join(b.text for b in response.content if b.type == "text")
                        try:
                            answer.data = json.loads(text)
                        except ValueError:
                            answer.error = f"Final message was not valid JSON: {text[:300]}"
                        break

                    results = []
                    for call in calls:              # run every call, return all results in one user message
                        s0 = time.time()
                        try:
                            res = await mcp_session.call_tool(call.name, call.input)
                            text = "\n".join(c.text for c in res.content if getattr(c, "type", "") == "text")
                            err = bool(getattr(res, "is_error", False)) or text.lstrip().startswith('{\n "error"')
                        except Exception as e:      # tool crashed: tell the model rather than stopping
                            text, err = f"Tool error: {e}", True
                        step = Step(call.name, dict(call.input), text, time.time() - s0, err)
                        answer.steps.append(step)
                        if on_step:
                            on_step(step)
                        results.append({"type": "tool_result", "tool_use_id": call.id, "content": text, "is_error": err})
                    messages.append({"role": "user", "content": results})
    finally:
        if hasattr(client, "close"):   # close before asyncio.run tears the loop down
            await client.close()

    answer.usage = usage
    answer.cost_usd = _cost(model, usage)
    answer.seconds = time.time() - t0
    return answer


def ask(question: str, on_step: Callable[[Step], None] | None = None, **kw) -> Answer:
    return asyncio.run(ask_async(question, on_step, **kw))
