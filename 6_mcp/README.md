# Week 6 — MCP: agents over the Model Context Protocol

**What this is:** the final week — building a multi-agent trading
floor where agents do not call each other directly. Instead, each
agent talks to shared tools through MCP servers (accounts, market,
push notifications), and a central floor coordinates them. This is
how real agent systems stay modular: tools are servers, agents are
clients, and the protocol (not the framework) is the contract.

## Layout

| Path | What it is |
|---|---|
| `1_lab1.ipynb` … `5_lab5.ipynb` | Labs building up to the trading floor |
| `backend/` | MCP servers and the trading floor: `accounts_server.py`, `market_server.py`, `push_server.py`, `mcp_servers.py`, `trading_floor.py`, `traders.py`, `database.py`, `templates.py`, `tracers.py` |
| `frontend/` | Vite/TypeScript dashboard |
| `demo/` | Gradio UI (`app.py` launches it) |
| `memory/` | Memory experiments for the floor |

## Problems this week teaches you to solve

- Exposing tools as MCP servers so any agent (any framework) can
  use them without bespoke integrations.
- Coordinating many agents safely around shared state (accounts,
  market simulation) with a central floor instead of peer-to-peer
  chaos.
- Tracing agent runs locally: `backend/tracers.py` implements a
  custom `TracingProcessor` that writes spans to a local SQLite
  database — no external tracing service required.
- Context engineering: giving agents exactly the market/account
  context they need, when they need it, through MCP resources and
  tools rather than giant prompts.

## Run it

```bash
cd ~/git-repos/elkhand/agents/6_mcp
uv run app.py   # Gradio dashboard; needs OPENAI_API_KEY in ../.env
```

`community_contributions/` holds student variants of the floor.

## Running the trading floor against the local Splash model

Traders and the Researcher accept `"splash"` as the model name,
which routes through the local OpenAI-compatible server
(`http://127.0.0.1:8000/v1`, Glimmer Q8_0):

```python
Trader(name="Local", model_name="splash")
```

`SPLASH_MODEL`, `SPLASH_BASE_URL`, and `SPLASH_API_KEY` (default
`local`) override the defaults. All other model names behave as
before (OpenAI, DeepSeek, Grok, Gemini, OpenRouter).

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
