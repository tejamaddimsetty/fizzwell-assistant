#!/usr/bin/env bash
# One command to run everything. First run creates .venv and installs dependencies.
#   ./run.sh "What was UK CAC in September 2026?"   ask one question
#   ./run.sh --all                                   the 10 brief questions -> answers.md
#   ./run.sh ui                                      local web page (http://localhost:8501)
#   ./run.sh test                                    metric tests (no API key needed)
#   ./run.sh eval [golden|unseen] [baseline]         score the assistant (or the plain text-to-SQL baseline)
#   ./run.sh server                                  the MCP server on stdio (for Claude Desktop etc.)
set -euo pipefail
cd "$(dirname "$0")"

# Optional: ANTHROPIC_API_KEY=... in .env (gitignored). An exported key wins.
if [ -z "${ANTHROPIC_API_KEY:-}" ] && [ -f .env ]; then set -a; . ./.env; set +a; fi

if [ ! -x .venv/bin/python ]; then
  echo "First run: creating .venv and installing dependencies..." >&2
  python3 -m venv .venv
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -e ".[dev]"
fi

case "${1:-}" in
  ui)     exec .venv/bin/streamlit run src/fizz/ui.py ;;
  test)   exec .venv/bin/python -m pytest -q ;;
  eval)   exec .venv/bin/python evals/run_evals.py "${2:-golden}" ${3:-} ;;
  server) exec .venv/bin/python -m fizz.server ;;
  *)      exec .venv/bin/fizz "$@" ;;
esac
