# Week 2 — OpenAI Agents SDK

**What this is:** your first proper agent framework. You learn the
OpenAI Agents SDK (`Runner`, agents, handoffs, structured outputs,
tracing) and finish with a multi-agent **Deep Research** system:
planner → parallel searchers → writer → email.

## Labs

| Notebook | What you build |
|---|---|
| `1_lab1.ipynb` | First SDK agent: tools, handoffs, structured output |
| `2_lab2.ipynb` | Orchestration: planning, parallel work, synthesis |
| `3_lab3.ipynb` | Guardrails, sessions, and tracing |
| `4_lab4.ipynb` | **Deep Research** (see `deep_research/`) |

## Deep Research (`deep_research/`)

A Gradio app where a `ResearchManager` orchestrates four agents:

- `planner_agent.py` — turns a query into a list of web searches
- `search_agent.py` — runs each search (in parallel via `asyncio.gather`)
- `writer_agent.py` — synthesizes the results into a report
- `email_agent.py` — sends the report by email

`messenger.py` handles the email plumbing; `simple.py` is the
no-frills version. `research_manager.py` wraps the whole run in a
`trace()` so it shows up in the OpenAI traces dashboard.

## Problems this week teaches you to solve

- Decomposing a research task into plan → gather → write, with
  agents specialized per stage instead of one monolithic prompt.
- Running independent searches concurrently instead of serially.
- Enforcing output shape with structured output (Pydantic models)
  instead of parsing free text.
- Handing off between agents when one agent is the wrong tool for
  the job.
- Tracing a multi-agent run end to end to see which agent did what.

## Run it

```bash
cd ~/git-repos/elkhand/agents/2_openai/deep_research
uv run app.py   # Gradio; needs OPENAI_API_KEY (and email vars) in ../../.env
```

`code/orders.py` is a small orders-domain example used in the labs.

## Running against the local Splash model

Start the Splash server, then:

```bash
USE_SPLASH=1 uv run app.py   # in 2_openai/deep_research
```

Every agent (planner, search, writer, email) then runs on the local
Glimmer Q8_0 model through `OpenAIChatCompletionsModel` instead of
the OpenAI API. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and
`SPLASH_API_KEY` (default `local`) override the defaults. Without
`USE_SPLASH=1` the agents use `DEFAULT_MODEL_NAME` (default
`gpt-5.4-mini`) as before.
