# Week 1 — Foundations

**What this is:** the on-ramp to agentic AI. You learn the mental
model of an agent (perceive → reason → act → reflect), how to call
an LLM with tools, and how to build your first complete agent
without any framework — just the OpenAI API and plain Python.

## Labs

| Notebook | What you build |
|---|---|
| `1_lab1.ipynb` | First tool-calling agent: the model decides when to call a function |
| `2_lab2.ipynb` | Multi-step agent loop, evaluator patterns |
| `3_lab3.ipynb` | RAG basics: load, chunk, retrieve, answer from your own documents |
| `4_lab4.ipynb` | **The Digital Twin** — a personal assistant that knows your profile (see `twin/`) |
| `5_extra.ipynb` | Stretch exercises |

## The Digital Twin (`twin/`)

A Gradio app (`app.py`) that answers questions as you would, using
your résumé/profile context (`context.py`, `linkedin.pdf`).
`tools.py` gives it three tools: `push` (Pushover notification),
`record_user_details` (remember the person talking to it), and
`record_unknown_question` (log what it couldn't answer so you can
improve it later).

## Problems this week teaches you to solve

- Turning a prompt into an agent: letting the model choose tools
  instead of hard-coding every step.
- Giving an agent memory of the conversation and of the user.
- Grounding answers in your own documents (RAG) instead of the
  model's memory.
- Evaluating whether an agent actually did what it claimed.
- Handling tool failures, unknown questions, and bad inputs
  gracefully instead of crashing.

## Run it

```bash
cd ~/git-repos/elkhand/agents
uv run 1_foundations/twin/app.py   # Digital Twin (needs OPENAI_API_KEY in ../.env)
```

Notebooks run in the repo-root environment (`uv run jupyter …` or
open them in VS Code). `emails.txt` holds sample input for the
labs. `community_contributions/` contains student variants of the
same exercises.

## Running against the local Splash model

Start the Splash server (see `4_langchain_langgraph/README.md`), then:

```bash
USE_SPLASH=1 uv run 1_foundations/twin/app.py
```

This points the Digital Twin at `http://127.0.0.1:8000/v1` with the
Glimmer Q8_0 model instead of OpenAI. `SPLASH_MODEL`,
`SPLASH_BASE_URL`, and `SPLASH_API_KEY` (default `local`) override
the defaults. Without `USE_SPLASH=1` the app uses OpenAI as before.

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
