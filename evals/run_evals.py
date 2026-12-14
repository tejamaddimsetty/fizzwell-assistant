"""Score the assistant against expected answers.

  python evals/run_evals.py golden     the 10 brief questions (numbers from evals/sql/golden_raw.sql)
  python evals/run_evals.py unseen     extra questions, incl. ones the data can't answer

Checks per question (only those the YAML specifies):
  answerable     the answerable verdict matches
  premise        "wrong" expected -> premise_check starts with "wrong"
  figures        each expected value appears in the answer's figures (within tol; a list = any of)
  must_cite      the named notes are in notes_used
  must_mention   for each group, at least one keyword appears in answer + caveats + premise (case-insensitive)
  must_contain   each string appears in the answer text
Writes evals/results_<set>.md with the table and each answer.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fizz import agent  # noqa: E402


def score(case: dict, a: agent.Answer) -> dict[str, bool]:
    checks: dict[str, bool] = {}
    if a.error or not a.data:
        return {"ran": False}
    d = a.data
    text = " ".join([d["answer"], d["premise_check"], d["method"], *d["caveats"], *a.tool_caveats]).lower()
    if "answerable" in case:
        want = case["answerable"]
        checks["answerable"] = d["answerable"] in (want if isinstance(want, list) else [want])
    if case.get("premise") == "wrong":
        checks["premise"] = d["premise_check"].lower().startswith("wrong")
    for f in case.get("figures", []):
        wanted = f["value"] if isinstance(f["value"], list) else [f["value"]]
        ok = any(abs(x["value"] - v) <= f.get("tol", 0) for x in d["figures"] for v in wanted)
        checks[f"fig {f.get('label', f['value'])}"] = ok
    for n in case.get("must_cite", []):
        checks[f"cites {n}"] = n in d["notes_used"]
    for group in case.get("must_mention_any", []):
        checks[f"mentions {group[0]}"] = any(k.lower() in text for k in group)
    for s in case.get("must_contain", []):
        checks[f"says {s}"] = s.lower() in d["answer"].lower()
    return checks


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "golden"
    baseline = len(sys.argv) > 2 and sys.argv[2] == "baseline"   # plain text-to-SQL, for comparison
    cases = yaml.safe_load((ROOT / "evals" / f"{which}.yaml").read_text())
    rows, details, total_cost, passed_all = [], [], 0.0, 0
    for c in cases:
        print(f"{c['id']}: {c['question'][:80]}", file=sys.stderr)
        a = agent.ask(c["question"], baseline=baseline)
        total_cost += a.cost_usd
        checks = score(c, a)
        ok = all(checks.values())
        passed_all += ok
        failed = [k for k, v in checks.items() if not v]
        rows.append(f"| {c['id']} | {'PASS' if ok else 'FAIL'} | {sum(checks.values())}/{len(checks)} | "
                    f"{', '.join(failed) or ''} | {len(a.steps)} | ${a.cost_usd:.3f} |")
        details.append(f"### {c['id']}. {c['question']}\n\n{a.to_markdown()}\n")
        print(f"   {'PASS' if ok else 'FAIL'} {failed}", file=sys.stderr)
    table = ["| id | result | checks | failed | tool calls | cost |", "|---|---|---|---|---|---|", *rows]
    label = which + ("_baseline" if baseline else "")
    summary = f"**{passed_all}/{len(cases)} passed** · total cost ${total_cost:.2f} · model {agent.MODEL}"
    out = ROOT / "evals" / f"results_{label}.md"
    out.write_text(f"# Eval results: {label}\n\n{summary}\n\n" + "\n".join(table) + "\n\n---\n\n" + "\n---\n\n".join(details))
    print("\n".join(table) + f"\n\n{summary}\nWrote {out}")


if __name__ == "__main__":
    main()
