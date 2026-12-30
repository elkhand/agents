# Agent loop — Week 5, Day 5: one orchestrator, many frameworks

**What this is:** the capstone of Week 5. An ADK agent
(`orchestrator.py`) owns the goal and the decisions; its tools do
the mechanics — authoring a shared look, launching each
framework's builder worker as a subprocess, waiting for the team,
playing each finished game in a real browser to QA it, and sending
a builder back once to fix a game that does not work. The workers
are the Day 1–4 builds (ADK, Strands, Pydantic AI, MAF, Agno,
Mastra), all working one shared board.

**Problems it teaches you to solve**

- Orchestrating heterogeneous agents (different frameworks and
  models) under one decision-making agent instead of scripting
  every step.
- Coordinating through a durable shared board so a crashed or
  disconnected worker's progress survives.
- Verifying agent output with real execution (browser QA) and
  feeding failures back for exactly one fix attempt.
- Keeping the whole run on one event loop so subprocess and MCP
  teardown stay clean.

See `lab.md` for the full brief and `catalog.py` / `prompts.py`
for the game catalog and prompts.

## Running against the local Splash model

Start the Splash server, then run the worker(s) in this folder with
`USE_SPLASH=1` (e.g. `USE_SPLASH=1 uv run *_worker.py`, or
`USE_SPLASH=1 npm run worker` for Mastra). The model becomes the
local Glimmer Q8_0 at `http://127.0.0.1:8000/v1` instead of the
cloud default. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and
`SPLASH_API_KEY` (default `local`) override the defaults.

### Where `USE_SPLASH` is defined

`USE_SPLASH` is a **process environment variable**, not a Python
setting — nothing is hardcoded. Define it one of these ways:

1. **Per run (recommended):** `USE_SPLASH=1 uv run <app>` — affects
   only that invocation.
2. **Shell export:** `export USE_SPLASH=1` for a session.
3. **Repo-root `.env`:** almost every entry point calls
   `load_dotenv(override=True)` before reading it (Mastra's
   `env.ts` searches upward for the same file), so a line there
   works too — but it flips *every* app, so keep it commented out
   unless you always want local. The one exception is
   `5_agent_loop/config.py`, which reads the shell environment
   only.

`SPLASH_MODEL`, `SPLASH_BASE_URL`, and `SPLASH_API_KEY` work the
same way and all have working defaults, so none of them need to be
set. `SPLASH_API_KEY` is **not a real secret**: your Splash server
is unauthenticated on loopback, but the OpenAI SDKs refuse to build
a client without a non-empty key, so `local` is the standard
placeholder (it becomes meaningful only if you enable Splash auth
or expose the server beyond `127.0.0.1`).

**Defaults unchanged:** without `USE_SPLASH=1`, every example uses
its original cloud model exactly as before.
