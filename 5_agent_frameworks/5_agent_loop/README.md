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
