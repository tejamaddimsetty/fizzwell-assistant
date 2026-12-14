# Fizzwell performance assistant

Ask a performance question in plain English. You get the number, its period and market, how it was worked out, the notes it relied on, and any data caveats. You also get a clear "can't answer" or "the premise is wrong" when that's the truth.

## Setup (about 2 minutes)
**You need:** macOS or Linux (Windows: use WSL), Python 3.11+ (`python3 --version`), and an Anthropic API key with a few dollars of credit. Get one at console.anthropic.com → Settings → API Keys → Create Key.

1. **Get the code**
   ```bash
   git clone <this-repo-url> fizzwell-assistant && cd fizzwell-assistant
   ```
2. **Add your key.** Copy the template, then paste your key after `ANTHROPIC_API_KEY=` (no quotes or spaces):
   ```bash
   cp .env.example .env
   ```
   `.env` is gitignored, so it is never committed. Alternatively, `export ANTHROPIC_API_KEY=...` in your shell, which takes priority over `.env`.
3. **Run it.** The first run creates `.venv` and installs the dependencies (about a minute). Later runs start straight away.
   ```bash
   ./run.sh "What was UK CAC in September 2026?"
   ```

## Commands
```bash
./run.sh "your question"   # one question; tool calls stream to stderr
./run.sh --all             # the 10 brief questions -> answers.md (~$0.50)
./run.sh ui                # web page at http://localhost:8501
./run.sh test              # 23 offline tests, no key needed
./run.sh eval golden       # score the 10 brief questions vs hand-checked SQL
./run.sh eval unseen       # score 15 extra questions (traps, missing data, writes)
./run.sh server            # the MCP server on stdio
```
**Claude Desktop:** add `{"mcpServers": {"fizzwell": {"command": "/full/path/to/run.sh", "args": ["server"]}}}` to `claude_desktop_config.json`, then restart Claude Desktop.

**Settings** (env or `.env`): `FIZZ_MODEL` (default `claude-opus-5-5`), `FIZZ_EFFORT` (default `medium`). Each question costs about $0.02–0.12.

**Troubleshooting:**
- `Permission denied`: run `chmod +x run.sh`.
- `authentication_error`: the key in `.env` is wrong or has spaces or quotes around it.
- `credit balance is too low`: add credit in the Console under Billing.
- Broken install: `rm -rf .venv` and run again.

## How it works
```mermaid
flowchart TD
    Q["Your question<br/>CLI, web page or Claude Desktop"] --> A["Agent loop (agent.py)<br/>Claude picks the next tool"]
    A -->|tool call| S["MCP server (server.py)<br/>4 read-only tools"]
    S --> D["Read-only data layer<br/>clean views, metrics, caveats"]
    D -->|rows + caveats, up to 12 rounds| A
    A -->|final JSON| R["Structured answer<br/>number, method, notes, caveats"]
```
Inside every tool call:
```mermaid
flowchart LR
    T["Raw tables<br/>opened read-only"] --> V["views.sql<br/>dedupe, filter, GBP"]
    V --> M["get_metric or run_sql<br/>defined maths"]
    M --> I["issues.py<br/>attach caveats by scope"]
```

## Design
- **MCP server** (`src/fizz/server.py`) with four read-only tools:
  - `describe_data`: what exists in the data.
  - `search_notes`: searches the 14 notes.
  - `get_metric`: computes the defined metrics.
  - `run_sql`: one SELECT on the cleaned views, for questions no metric covers.
- **Read-only, three ways** (`db.py`): SQLite `mode=ro`, `PRAGMA query_only`, and a single-SELECT check backed by an authorizer that refuses writes.
- **Definitions are code, not prompt.** `views.sql` applies each rule from the notes:
  - reportable orders only, with staff accounts excluded;
  - duplicate spend rows removed;
  - money converted to GBP at the monthly rate.

  `metrics.py` implements metric-definitions v2. The model picks a metric; it never re-derives a definition.
- **Caveats are attached, not remembered.** `issues.py` maps each known data problem to the dates, markets and platforms it affects. Any result touching that slice carries the caveat, whether it came from a metric or from the model's own SQL.
- **Agent loop** (`agent.py`): our own loop, so every step is visible.
  - Claude Opus 5.5 with adaptive thinking.
  - The system prompt holds the rules plus all 14 notes (about 6 KB, so no vector search) and is cached.
  - The answer must match a JSON schema (answerable, premise check, figures, method, notes, caveats).
- **Interfaces:** command line and a Streamlit page (`ui.py`) share the same `agent.ask()`.

## How I checked the answers
1. Wrote each of the 10 answers by hand in SQL against the **raw tables**, independent of my views (`evals/sql/golden_raw.sql`), and recorded them in `evals/golden.yaml`.
2. `test_metrics.py` checks every metric function against those numbers, plus the read-only guards and the caveat triggers. `test_agent_loop.py` runs the full loop over MCP with a scripted model.
3. `run_evals.py` runs the real assistant and checks figures (within tolerance), notes cited, required caveats, and the answerable and premise verdicts. Results are in `evals/results_*.md`: **10/10** brief questions and **15/15** unseen ones, which include out-of-range dates, missing data, a wrong premise and a delete request. The unseen checks are lighter, mostly the verdict.

What surfaced along the way: the 8 Sep "exact" duplicates aren't exact; 12 US orders are labelled GBP; SUMMER20 ran to 22 Aug, not 20 Aug. Q5's premise is wrong (August was the outlier), and so is Q9's (no market hit 3.0).

## Next steps
- **Checker pass:** a second, cheaper model reviews each draft against the rules (premise check, caveats carried, no recommendation beyond the data) before it is returned.
- **Stronger evals:** run each question several times to measure variance, add exact-figure checks to the unseen set, and grow it from real questions logged with their answers.
- **Notes retrieval:** swap the keyword search for embeddings once the notes outgrow the prompt.
- **Data-quality monitors:** turn the `issues.py` findings (duplicate loads, missing connector days, wrong currency) into scheduled checks that alert Growth Analytics.
- **Weekly-report mode** built on `weekly-report-template.md`.
- **Hosting:** run the MCP server centrally so the team can use it from Claude Desktop without a local copy.

Time spent: 45 minutes.
