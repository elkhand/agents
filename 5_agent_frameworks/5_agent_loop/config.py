"""The two models the agent loop uses, kept in one place so they are easy to swap.

The orchestrator (Google ADK) authors the shared look and the hub page; the five
workers build the games. The demo uses the bigger models. To run cheaply, change
the two defaults below to the commented alternatives (or set the matching env var
for a one-off run).
"""

import os

from dotenv import load_dotenv

# Load the repo-root .env before reading model ids, so config.py works
# when imported standalone (css_agent / qa_agent / orchestrator), not
# only via agent_loop.py. Idempotent when the caller already loaded it.
load_dotenv(override=True)

USE_SPLASH = os.environ.get("USE_SPLASH", "") == "1"
if USE_SPLASH:
    # Local Splash: every ADK agent in the loop runs on the local
    # OpenAI-compatible model through LiteLLM (see SWAP_AI.md).
    ORCHESTRATOR_MODEL = WORKER_MODEL = os.getenv("SPLASH_MODEL", "unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0")
else:
    ORCHESTRATOR_MODEL = os.environ.get("ORCHESTRATOR_MODEL", "gemini-3.5-flash")  # cheaper: gemini-3.5-flash-lite
    WORKER_MODEL = os.environ.get("WORKER_MODEL", "gpt-5.5")  # cheaper: gpt-5.4-mini


def make_model(name):
    """Return a LiteLlm (local) or the plain model name (cloud)."""
    if USE_SPLASH:
        from google.adk.models.lite_llm import LiteLlm
        return LiteLlm(
            model="openai/" + os.getenv("SPLASH_MODEL", "unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0"),
            api_base=os.getenv("SPLASH_BASE_URL", "http://127.0.0.1:8000/v1"),
            api_key=os.getenv("SPLASH_API_KEY", "local"),
        )
    return name
