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
