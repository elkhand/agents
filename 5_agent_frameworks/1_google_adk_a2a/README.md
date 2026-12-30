# Google ADK + A2A — Week 5, Day 1

**What this is:** the first worker in the Week 5 comparison — a
single Google ADK `LlmAgent` that works a shared SQLite todo board
(`board.py`) using board tools plus a filesystem MCP server.
`worker.py` drives it as a subprocess; `a2a_demo/` shows the same
agent exposed over the Agent-to-Agent (A2A) protocol, with a
Spanish concierge agent and a task worker.

**Problems it teaches you to solve:** structuring an agent around
tools and a durable task board; running the same agent three ways
(`adk web`, `adk run`, subprocess); exposing an agent to other
agents over A2A instead of bespoke APIs.

See `SWAP_AI.md` to point ADK at any OpenAI-compatible endpoint
(local Splash included) via LiteLLM.

## Running against the local Splash model

Start the Splash server, then run the worker(s) in this folder with
`USE_SPLASH=1` (e.g. `USE_SPLASH=1 uv run *_worker.py`, or
`USE_SPLASH=1 npm run worker` for Mastra). The model becomes the
local Glimmer Q8_0 at `http://127.0.0.1:8000/v1` instead of the
cloud default. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and
`SPLASH_API_KEY` (default `local`) override the defaults.
