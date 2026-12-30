from agents import Agent, WebSearchTool, ModelSettings, OpenAIChatCompletionsModel
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)
MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-5.4-mini")
# Local Splash support: USE_SPLASH=1 routes every agent through the local
# OpenAI-compatible server instead of the OpenAI API. See README.md.
USE_SPLASH = os.getenv("USE_SPLASH", "") == "1"
if USE_SPLASH:
    MODEL = OpenAIChatCompletionsModel(
        model=os.getenv("SPLASH_MODEL", "unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0"),
        openai_client=AsyncOpenAI(
            base_url=os.getenv("SPLASH_BASE_URL", "http://127.0.0.1:8000/v1"),
            api_key=os.getenv("SPLASH_API_KEY", "local"),
        ),
    )
else:
    MODEL = MODEL_NAME


INSTRUCTIONS = """
You are a research assistant. Given a search term, you search the web for that term and 
produce a concise summary of the results. The summary must 2-3 paragraphs and less than 300 words.
Capture the main points and be succinct. Reply only with the summary.
"""

settings = ModelSettings(tool_choice="required")
tools = [WebSearchTool()]

search_agent = Agent(name="Search Agent", instructions=INSTRUCTIONS, tools=tools, model=MODEL, model_settings=settings)