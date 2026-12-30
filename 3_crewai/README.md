# Week 3 — CrewAI: role-based multi-agent teams

**What this week is about:** building agents as *crews* — teams of
role-playing agents (researcher, analyst, coder, …) assigned tasks
in YAML, coordinated by `Process.sequential` or
`Process.hierarchical`. CrewAI's mental model mirrors a human team:
each agent has a persona, tools, and a job; a manager agent (in
hierarchical mode) delegates, reviews, and routes work.

**Problems this week teaches you to solve**

- Splitting a job into specialized roles instead of one overloaded
  prompt (research → analysis → report; propose → oppose → decide).
- Letting a manager agent delegate and review instead of scripting
  every handoff yourself.
- Producing structured deliverables (reports, code, decisions) from
  a crew, with per-agent tools and memory.
- Running crews against a **local** OpenAI-compatible model
  (Splash) instead of a cloud API — see `coursework/`, which adapts
  the reference crews to `provider="hosted_vllm"` at
  `http://127.0.0.1:8000/v1`.

**Layout:** `reference/` holds the six canonical crews
(`researcher`, `financial_researcher`, `debate`, `coder`,
`engineering_team`, `stock_picker`); `coursework/` holds local
adaptations of the same projects (untracked, gitignored `.env`).

---

# Welcome to CrewAI week!

## Installing Crew

__Windows users: be sure to have installed the MS Build Tools per initial setup instructions otherwise you’ll get a complex error involving chroma when you install crewai. Here are [instructions](https://chatgpt.com/share/67b0b762-327c-8012-b809-b4ec3b9e7be0). A student also mentioned that [these instructions](https://github.com/bycloudai/InstallVSBuildToolsWindows) might be helpful for people on Windows 11.__

To start, run this command in the project root (agents):

`uv tool list`

To see the tools you have installed in your environment. If you have the crewai tool, then uninstall it with:

`uv tool uninstall crewai`

Now install crewai, and if you use this then you will have EXACTLY the same version as me:

`uv tool install crewai==1.14.4 --python 3.13`

The `--python 3.13` part is there because CrewAI 1.14.4 doesn't work with Python 3.14. uv downloads Python 3.13 if you don't have it.

And then do `uv tool list` to confirm you have CrewAI 1.14.4!

I recommend staying on 1.14.4 for this week. Newer versions of CrewAI create projects with JSON files, and the videos and my projects use YAML. If you do use a newer version, this command creates a project with the YAML layout:

`crewai create crew [project_name] --classic`

If you installed CrewAI without `--python 3.13`, you might hit an error involving 'chroma_server_nofile' (thank you June C.). If this happens, please run this: `uv tool install crewai==1.14.4 --python 3.13 --reinstall`

### If you have an Intel Mac

CrewAI 1.14.4 needs a version of the `lancedb` package that isn't available for Intel Macs. These steps from a student use an older version of it.

1. Create a file called `overrides.txt` with this line in it: `lancedb==0.25.3`

2. In the same directory, run this command:  
`uv tool install crewai==1.14.4 --python 3.13 --overrides overrides.txt --no-build`

3. Add this to the end of `pyproject.toml` in each Crew project, then run `crewai install` in that project:

```toml
[tool.uv]
override-dependencies = ["lancedb==0.25.3"]
required-environments = ["sys_platform == 'darwin' and platform_machine == 'x86_64'"]
```

### Coding Agents

If you'd like to use Coding Agents to help with CrewAI, then here are instructions:  

1. Install node if you don't have it on your system:
https://nodejs.org/en/download

2. Run this command:  
`npx skills add crewaiinc/skills`

## How to work together

See CrewAI docs here: https://docs.crewai.com/en/introduction

My projects are all in this directory:

`agents/3_crewai/reference/`

You should create your versions in:

`agents/3_crewai/coursework`

And copy across prompts from the reference implementation to save time.

## Creating a CrewAI project

From the `3_crewai` directory:

`crewai create crew [project_name]`

Then add this line to every agent in `agents.yaml`:

`llm: openai/gpt-5.4-mini`

CrewAI 1.14.4 uses `gpt-4.1-mini` for any agent without an `llm` line, and OpenAI shuts that model down on January 14, 2027. The models listed in the setup questions are also old. You can pick any of them, because the `llm` line replaces your choice.

Each new project has an `AGENTS.md` from CrewAI with examples that use `gpt-4o` and `gpt-4o-mini`. These shut down on the same day. If you use a Coding Agent, tell it to use `openai/gpt-5.4-mini`.

If `crewai create` made a `.env` file in your new project, delete it. CrewAI only reads the nearest `.env` file. Your other keys are in the one in the project root (agents).

The financial researcher and the stock picker search the web with Serper. They need a free `SERPER_API_KEY` from https://serper.dev in your `.env` file.

## Community Contributions

It would be great to see your PRs in community_contributions! But please trim back the projects - make them concise.

## Docker for the coding crews

Two of the reference crews, `coder` and `engineering_team`, run the code their agents write inside a Docker container, so anything generated stays sandboxed away from your machine. To run those two projects you'll need Docker installed and running first (the other crews don't need it).

Install Docker Desktop here, then start it so the Docker engine is running before you `crewai run`:

https://www.docker.com/products/docker-desktop/

On Linux, use Docker Desktop for Linux from that page, or install Docker Engine directly: https://docs.docker.com/engine/install/

The first run downloads the container image, so give it a minute the first time.

## Running the reference crews against the local Splash model

Start the Splash server, then run any reference crew with:

```bash
USE_SPLASH=1 uv run --project 3_crewai/reference/researcher researcher   # example
```

With `USE_SPLASH=1` every agent in `reference/*/src/*/crew.py` gets
a `hosted_vllm` LLM pointed at `http://127.0.0.1:8000/v1` (bare
Glimmer Q8_0 model id, `temperature=0.2`) instead of CrewAI's
default OpenAI LLM. `SPLASH_MODEL`, `SPLASH_BASE_URL`, and
`SPLASH_API_KEY` (default `local`) override the defaults. The
`coursework/` adaptations already default to Splash.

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
