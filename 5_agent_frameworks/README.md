# Week 5 — Agent frameworks, side by side

**What this week is about:** the same job — work a shared task
board using a filesystem MCP server — rebuilt in five different
frameworks, so you can compare how each one structures an agent,
tools, and memory. Every worker is a plain subprocess that claims
one task from a shared SQLite board (`board.py`, WAL mode), does
the work, and exits. Day 5 then wires them together under one
orchestrator.

| Folder | Framework | Notes |
|---|---|---|
| `1_google_adk_a2a/` | Google ADK (+ A2A demo) | `LlmAgent`, `adk web` / `adk run`; A2A server demo |
| `2_strands_pydantic/` | AWS Strands + Pydantic AI | Two workers, same board contract |
| `3_maf_agno/` | Microsoft Agent Framework + Agno | MAF and Agno workers, same contract |
| `4_mastra/` | Mastra (TypeScript) | Steps 1–5, `worker.ts`, own board |
| `5_agent_loop/` | ADK orchestrator | An ADK agent launches the other frameworks' workers, QA's results in a browser, and sends failures back for one fix |

Each folder has its own README and a `SWAP_AI.md` explaining how to
point that framework at a different (including local, OpenAI-
compatible) model via LiteLLM.

## Problems this week teaches you to solve

- Choosing a framework by how it handles state, tools, and
  delegation — not by hype — using one identical task.
- Coordinating multiple agents through a **shared durable board**
  (SQLite) instead of in-process state, so a crashed worker's
  steps survive for the next one.
- Running heterogeneous agents (different frameworks, different
  models) under one orchestrator that owns decisions and delegates
  mechanics.
- Swapping model providers (cloud → local) without rewriting the
  agent, via OpenAI-compatible endpoints.

## Run a worker

```bash
cd ~/git-repos/elkhand/agents/5_agent_frameworks/2_strands_pydantic
uv run pydantic_worker.py            # standalone demo
uv run pydantic_worker.py 3 board.sqlite   # work one task on a shared board
```

## Running the workers against the local Splash model

Start the Splash server, then run any worker with:

```bash
USE_SPLASH=1 uv run pydantic_worker.py   # example: 2_strands_pydantic/
```

Each worker routes through the local OpenAI-compatible server
(`http://127.0.0.1:8000/v1`, Glimmer Q8_0) instead of its cloud
model. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and `SPLASH_API_KEY`
(default `local`) override the defaults. ADK-based workers use
LiteLLM; Mastra uses an OpenAI-compatible provider. The Day 5
orchestrator routes all of its ADK agents through `config.make_model`.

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
