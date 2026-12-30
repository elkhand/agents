# Sidekick — a personal co-worker agent

**What is this project?** A personal assistant that actually does
things instead of just chatting: it browses the web in a real
browser, searches, writes files in a sandbox, sends you push
notifications, and makes a PowerPoint slide — all through one
LangGraph `create_agent` worker wrapped in an evaluator loop that
checks the result against your success criteria and retries until
they are met (or asks you a question). The Gradio app shows the
worker's live plan alongside the conversation, and pauses for your
approval before sensitive actions.

**Problems it can solve**

- **Research and comparison tasks** — e.g. "find the best
  available 3-row EV SUV": it searches, compares price/range/
  availability, and gives one clear recommendation (verified:
  this exact run returns a table and a pick in minutes on the
  local model, ~20 s on OpenAI).
- **Web research with a real browser** — navigating sites,
  dismissing popups, reading pages, and handing off to a human
  for logins/captchas/2FA instead of failing.
- **File and document work** — writing and editing files in a
  sandbox, turning findings into a one-slide deck (`slide_kit.py`).
- **Notifications and follow-ups** — pushing results to your
  phone via Pushover when a task finishes.
- **Anything that needs a self-check** — the evaluator loop means
  a sloppy first answer gets sent back for another attempt instead
  of being shown to you as done.

It is a course project (Week 4, Labs 1–5), not a production
system: state is in-memory, the browser is headed, and models are
swappable between local Splash and OpenAI (see below).

---

# Sidekick — LangGraph agent with a Gradio front end

A single `create_agent` worker (LangGraph) wrapped in a homemade
evaluator loop: the worker attempts a task, an evaluator checks the
result against your success criteria, and the worker retries with
feedback (up to 3 attempts). Middleware adds a shared plan
(`TodoListMiddleware`), PII guardrails, a model-call limit, and a
human-approval pause for sensitive actions
(`send_push_notification`, `request_human_help`).

The worker has 47 tools: a headed Playwright browser and a sandbox
filesystem via MCP, Google Serper web search, Wikipedia, and a
Pushover notification tool.

## Files

| File | Role |
|---|---|
| `app.py` | Gradio front end (`uv run app.py`). Chat panel, plan panel, Go / Approve / Reset. |
| `sidekick.py` | `Sidekick` class: worker + evaluator loop, model selection (`make_model`). |
| `sidekick_tools.py` | Tool definitions and persistent MCP sessions (browser + filesystem). |
| `slide_kit.py` | Helpers to build a one-slide PowerPoint summary. |
| `styles.py` | Gradio theme / CSS / JS for the app. |
| `1_lab1.ipynb` … `5_lab5.ipynb` | Course labs that build up to this app. |
| `sandbox/` | Scratch directory the filesystem MCP server is allowed to touch. |

## Prerequisites

- Python 3.12, `uv` (the repo root `pyproject.toml` / `uv.lock`).
- Node.js / `npx` — the Playwright and filesystem MCP servers are
  started with `npx` on first run.
- Environment variables, loaded from the repo-root `.env`
  (`../.env`, gitignored) via `load_dotenv(override=True)`:

  | Variable | Used for |
  |---|---|
  | `OPENAI_API_KEY` | OpenAI model (`gpt-5.4-mini`) |
  | `SERPER_API_KEY` | Google Serper web search tool |
  | `PUSHOVER_TOKEN`, `PUSHOVER_USER` | `send_push_notification` tool |
  | `SPLASH_MODEL` (optional) | Override the local model id (default `unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0`) |
  | `SPLASH_BASE_URL` (optional) | Default `http://127.0.0.1:8000/v1` |
  | `SPLASH_API_KEY` (optional) | Default `local` |
  | `SIDEKICK_PROVIDER` (optional) | `local` (default) or `openai` |
  | `LANGSMITH_*` | Tracing (see below) |

## Run with the local Splash model (default)

Start the Splash server first (in another terminal), then the app:

```bash
# Terminal 1 — Splash server (keep running)
splash serve \
  --model unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0 \
  --max-context 1048576 \
  --max-concurrent-requests 1 \
  --weights original \
  --kv-format q4_gs32_zpf16 \
  --state-format fp32 \
  --activations bf16 \
  --default-reasoning-effort xhigh \
  --idle-release off \
  --persistent-cache \
  --max-cache-disk 64G \
  --cache-history-spacing 4K \
  --verify-rows auto \
  --thinking-token-budget 8192 \
  --gpu-share 90

# Terminal 2 — Sidekick app (local model by default)
cd ~/git-repos/elkhand/agents/4_langchain_langgraph
uv run app.py
```

Open the Gradio URL that prints (browser opens automatically).
The first run downloads the Playwright MCP package and starts a
headed browser; expect setup to take a minute or two.

Expect minutes, not seconds: on the local model each worker turn
takes roughly a minute (reasoning + 47 tools), versus ~20 seconds
on OpenAI. The evaluator may retry up to 3 attempts.

## Run with OpenAI instead

```bash
cd ~/git-repos/elkhand/agents/4_langchain_langgraph
uv run app.py --openai
# or, equivalently:
SIDEKICK_PROVIDER=openai uv run app.py
```

This uses `gpt-5.4-mini` for both the worker and the evaluator.
No Splash server is needed. `Sidekick(provider="openai")` and
`make_model("openai")` select it programmatically.

## Headless use (no Gradio)

Drive the same class directly, e.g.:

```python
import asyncio
from sidekick import Sidekick

async def main():
    sk = Sidekick()                       # local Splash by default
    # sk = Sidekick(provider="openai")   # or OpenAI
    await sk.setup()
    history = await sk.run_turn(
        "Find the best available 3-row EV SUV I can buy now.",
        "Name specific models with prices and ranges; end with one recommendation.",
        [],
    )
    for entry in history:
        print(entry)
    sk.cleanup()

asyncio.run(main())
```

## LangSmith tracing (optional)

Tracing is automatic for LangChain/LangGraph once enabled. Set in
the repo-root `.env` (gitignored):

```bash
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
LANGSMITH_AGENT_ID=udemyaiagent
LANGSMITH_AGENT_ENVIRONMENT=local
LANGSMITH_PROJECT=udemyaiagent-local
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=…   # your key; never commit this file
```

`LANGSMITH_PROJECT` matters: the installed `LangChainTracer`
routes by project name, not by agent ID, so without it traces land
in the auto-created `default` project instead of
`udemyaiagent-local`. Each run carries `thread_id` metadata (the
`Sidekick` id) and the `sidekick` tag.

Verify with the LangSmith Python SDK:

```bash
uv run python -c "
from dotenv import load_dotenv; load_dotenv(dotenv_path='../.env', override=True)
import os
from langsmith import Client
c = Client(api_url=os.environ['LANGSMITH_ENDPOINT'], api_key=os.environ['LANGSMITH_API_KEY'])
print(len(list(c.list_runs(project_name='udemyaiagent-local', limit=10, order_by='start_time DESC'))), 'recent runs')
"
```

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `Connection refused` / model errors on local run | Splash server not started, or wrong `SPLASH_BASE_URL` |
| `401` / auth errors on OpenAI run | `OPENAI_API_KEY` missing from repo-root `.env` |
| Serper tool fails | `SERPER_API_KEY` missing |
| Browser never opens / MCP errors | `npx` / Node missing, or first-run package download still in progress |
| Traces in `default`, not `udemyaiagent-local` | `LANGSMITH_PROJECT` unset, or `LANGSMITH_TRACING` not `true` |
| Run hangs for minutes with no output | Normal on the local model with 47 tools; check LangSmith traces to see which call is pending |

State is in-memory (`InMemorySaver`): restarting the app loses the
conversation. That is fine for this course app; production use
needs a durable checkpointer (Postgres/SQLite).

## Upstream sync (2026-12-30)

This fork was 62 commits behind `ed-donner/agents:main`. The fork's
`main` was fast-forwarded to upstream `4e7de607` ("Fixes in weeks 3
to 6: Sidekick call limit, privacy and startup errors, PowerShell
commands, and lab errors") in a detached worktree, then the
Splash-provider PR was rebased onto it. Upstream had rewritten the
internals of `app.py` and `sidekick.py`; the local Splash default
was preserved through the rebase. What upstream changed:

**`app.py`**
- `setup()` now catches MCP-startup failures and reports the problem
  in the chat instead of crashing the app.
- New **Decline** button: `resume(history, approved=False)` rejects
  paused actions and finishes the turn instead of retrying them.
- `approval_buttons()` helper shows Approve/Decline only while the
  Sidekick is waiting; `process_message` guards against clicking
  before setup finishes or while paused.
- `reset()` reuses `setup()` instead of duplicating its logic.

**`sidekick.py`**
- Run config moved to `self.config` in `__init__` (the
  `thread_id` metadata and `sidekick` tag from the local tracing
  change now live there).
- Model-call limit is now `MAX_MODEL_CALLS` with
  `exit_behavior="error"`; `ModelCallLimitExceededError` stops the
  attempt cleanly with a message instead of crashing.
- `TolerateToolErrors` marks failed tool calls with
  `status="error"`; the evaluator sees which calls failed or were
  declined, and which belong to earlier requests (`turn_start`).
- `evaluate()` takes a single request string (success criteria are
  embedded in the request, PII-redacted) instead of separate
  message/criteria arguments.

The local provider switch (`make_model`, `--openai` /
`SIDEKICK_PROVIDER`) is unchanged by the sync: Splash remains the
default, OpenAI remains the opt-in.

### Where the model choice is defined

This folder uses `SIDEKICK_PROVIDER` (not `USE_SPLASH` like the
other weeks): `local` (default) or `openai`, set via
`--openai`, the environment, or `Sidekick(provider=…)`.
`SPLASH_MODEL`, `SPLASH_BASE_URL`, and `SPLASH_API_KEY` all have
working defaults. `SPLASH_API_KEY` is **not a real secret** — your
Splash server is unauthenticated on loopback, but the OpenAI SDKs
require a non-empty key string, so `local` is the standard
placeholder.
