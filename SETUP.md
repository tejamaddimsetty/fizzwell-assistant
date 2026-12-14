# Setup and reference

## Install (about 2 minutes)
**You need:** macOS or Linux (Windows: use WSL), Python 3.11+ (`python3 --version`), and an Anthropic API key with a few dollars of credit. Get one at console.anthropic.com → Settings → API Keys → Create Key.

1. **Get the code**
   ```bash
   git clone https://github.com/tejamaddimsetty/fizzwell-assistant.git fizzwell-assistant && cd fizzwell-assistant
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

- Tests pass but live runs fail: check the key with `./run.sh "test"` and read the error at the top of the output.

## Repo layout
```
run.sh              one entry point (bootstraps .venv)
src/fizz/
  server.py         MCP server: describe_data, search_notes, get_metric, run_sql
  agent.py          agent loop, answer schema, cost tracking
  db.py             read-only connection, SELECT guard, authorizer
  views.sql         cleaned views (dedupe, filters, GBP)
  metrics.py        metric-definitions v2 as code
  issues.py         known data problems -> scoped caveats
  notes.py          notes search
  prompt.md         system prompt (rules only, no answers)
  cli.py, ui.py     command line and Streamlit page
evals/              golden + unseen questions, raw-SQL checks, tests, results
data/               fizzwell.db and the 14 notes
```
