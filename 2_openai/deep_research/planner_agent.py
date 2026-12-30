from pydantic import BaseModel, Field
from agents import Agent, OpenAIChatCompletionsModel
from openai import AsyncOpenAI
import os
from dotenv import load_dotenv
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

HOW_MANY_SEARCHES = int(os.getenv("HOW_MANY_SEARCHES", 5))


INSTRUCTIONS = f"""
You are a research assistant. Given a user query, come up with a set of web searches
to perform to best answer the query. Output {HOW_MANY_SEARCHES} terms to query for.
"""

class WebSearchItem(BaseModel):
    reason: str = Field(description="Your reasoning for why this search is important to the query.")
    query: str = Field(description="The search term to use for the web search.")


class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(description="A list of web searches to perform to best answer the query.")
    
planner_agent = Agent(name="Planner Agent", instructions=INSTRUCTIONS, model=MODEL, output_type=WebSearchPlan)