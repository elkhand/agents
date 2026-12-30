# Microsoft Agent Framework + Agno — Week 5, Day 3

**What this is:** the same board job rebuilt twice — once with the
Microsoft Agent Framework (`maf_worker.py`, the unified successor
to AutoGen + Semantic Kernel) and once with Agno
(`agno_worker.py`). Both run standalone demos and can join the
shared Day 5 board as one-task workers.

**Problems it teaches you to solve:** evaluating Microsoft's
unified framework against a lightweight alternative (Agno) on
identical work; migrating AutoGen/Semantic Kernel habits to the
current Microsoft SDK; keeping the worker contract framework-free.

See `SWAP_AI.md` for pointing either worker at a local model.

## Running against the local Splash model

Start the Splash server, then run the worker(s) in this folder with
`USE_SPLASH=1` (e.g. `USE_SPLASH=1 uv run *_worker.py`, or
`USE_SPLASH=1 npm run worker` for Mastra). The model becomes the
local Glimmer Q8_0 at `http://127.0.0.1:8000/v1` instead of the
cloud default. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and
`SPLASH_API_KEY` (default `local`) override the defaults.
