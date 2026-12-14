# Fizzwell performance assistant

Ask a performance question in plain English. You get the number, its period and market, how it was worked out, the notes it relied on, and any data caveats. You also get a clear "can't answer" or "the premise is wrong" when that's the truth.

## Run it
```bash
cp .env.example .env      # paste your Anthropic API key after the =
./run.sh "What was UK CAC in September 2026?"
./run.sh --all            # the 10 brief questions -> answers.md (~$0.50)
./run.sh ui               # web page at http://localhost:8501
```
Python 3.11+. The first run installs everything. Other commands, Claude Desktop setup and troubleshooting are in [SETUP.md](SETUP.md).

## How it works
```mermaid
flowchart LR
    Q[Question] --> A["Agent loop<br/>Claude"]
    A -->|tool call| S["MCP server<br/>4 read-only tools"]
    S --> V["views.sql<br/>cleaned data"] --> M["metric or SQL"] --> I["issues.py<br/>caveats"]
    I -->|rows + caveats| A
    A -->|final JSON| R["Answer: number, method,<br/>notes, caveats"]
```

## Design
- **Read-only, three ways** (`db.py`): SQLite `mode=ro`, `PRAGMA query_only`, and a SELECT-only check backed by an authorizer.
- **Definitions are code, not prompt.** `views.sql` applies the notes' rules (reportable orders, no staff accounts, duplicate spend removed, GBP at monthly FX). `metrics.py` implements metric-definitions v2; the model picks a metric and never re-derives one.
- **Caveats are attached, not remembered.** `issues.py` maps each known data problem to the dates, markets and platforms it affects. Any result in that slice carries the caveat, including the model's own SQL.
- **Agent loop** (`agent.py`): Claude Opus 5.5, all 14 notes in a cached system prompt, and an answer forced into a JSON schema (answerable, premise check, figures, method, notes, caveats).

## How I checked it
1. Each of the 10 answers written by hand in SQL on the **raw tables**, independent of the views (`evals/sql/golden_raw.sql`).
2. 23 offline tests: every metric against those numbers, the write guards, caveat triggers, and the full MCP loop with a scripted model.
3. Live evals score figures, notes cited, caveats and verdicts: **10/10** brief questions, **15/15** unseen (out-of-range dates, missing data, wrong premises, a delete request).

**Baseline** (`./run.sh eval golden baseline`): the same model and notes with one SQL tool on the raw tables, and no views, metric code or caveat code, scored **9/10** and **14/15**. Both misses were wording rather than wrong numbers. So on these questions the model alone is strong; it even spotted the non-exact duplicates. The value of the extra layer is that it does the same thing every time: fixed definitions, figures you can audit, and caveats that can't be skipped. Proving that needs repeated runs (next steps).

Found along the way: the 8 Sep "exact" duplicate spend rows aren't exact; 12 US orders are labelled GBP; SUMMER20 ran to 22 Aug, not 20 Aug.

## Next steps
- A checker pass: a cheaper second model reviews each draft against the rules.
- Repeated runs per question, assistant vs baseline, to measure consistency; exact-figure checks on the unseen set.
- Scheduled data-quality checks built from `issues.py` that alert Growth Analytics.

Time spent: 45 minutes.
