"""Command line.

  fizz "What was UK CAC in September 2026?"     one question, with its working
  fizz --all                                     the 10 brief questions -> answers.md
  fizz --questions evals/unseen.yaml --out x.md  any question file
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import agent

ROOT = Path(__file__).resolve().parents[2]


def _print_step(step: agent.Step) -> None:
    flag = " !" if step.is_error else ""
    print(f"  -> {step.tool} {json.dumps(step.input, ensure_ascii=False)[:160]}{flag}", file=sys.stderr)


def load_questions(path: Path) -> list[dict]:
    return yaml.safe_load(path.read_text())


def run_file(path: Path, out: Path) -> None:
    qs = load_questions(path)
    parts = [f"# Fizzwell assistant: answers\n\nGenerated {datetime.now():%Y-%m-%d %H:%M} by `fizz --all` "
             f"(model {agent.MODEL}, effort {agent.EFFORT}). Unedited output.\n"]
    total = 0.0
    for i, q in enumerate(qs, 1):
        print(f"[{i}/{len(qs)}] {q['question']}", file=sys.stderr)
        a = agent.ask(q["question"], on_step=_print_step)
        total += a.cost_usd
        parts.append(f"\n---\n\n## {i}. {q['question']}\n\n{a.to_markdown()}\n")
        out.write_text("\n".join(parts))      # write as we go, so a crash keeps earlier answers
    parts.append(f"\n---\n\nTotal model cost for this run: ${total:.2f}\n")
    out.write_text("\n".join(parts))
    print(f"Wrote {out} (${total:.2f})", file=sys.stderr)


def main() -> None:
    p = argparse.ArgumentParser(prog="fizz", description="Ask the Fizzwell performance assistant.")
    p.add_argument("question", nargs="*", help="question in plain English")
    p.add_argument("--all", action="store_true", help="answer the 10 brief questions into answers.md")
    p.add_argument("--questions", type=Path, help="YAML file of questions (list of {question: ...})")
    p.add_argument("--out", type=Path, default=ROOT / "answers.md")
    p.add_argument("--json", action="store_true", help="print the raw JSON answer")
    args = p.parse_args()

    if args.all or args.questions:
        run_file(args.questions or ROOT / "evals" / "golden.yaml", args.out)
        return
    if not args.question:
        p.error("ask a question, or use --all")
    a = agent.ask(" ".join(args.question), on_step=_print_step)
    print(json.dumps(a.data, indent=2) if args.json and a.data else a.to_markdown())


if __name__ == "__main__":
    main()
