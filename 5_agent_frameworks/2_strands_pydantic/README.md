# Strands + Pydantic AI — Week 5, Day 2

**What this is:** two workers on the same board contract — an AWS
Strands worker (`strands_worker.py`) and a Pydantic AI worker
(`pydantic_worker.py`). Both read `notes.txt`, translate it to
Spanish, write `spanish.txt`, and tick each board step off. Given
a task id and board path they join the Day 5 shared-board team
instead of running their own demo.

**Problems it teaches you to solve:** comparing a batteries-included
agent framework (Strands) with a type-safe, structured-output one
(Pydantic AI) on an identical job; keeping a worker's contract
stable while the framework underneath changes.

See `SWAP_AI.md` for pointing either worker at a local model.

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
