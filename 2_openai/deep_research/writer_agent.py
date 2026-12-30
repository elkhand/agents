from pydantic import BaseModel, Field
from agents import Agent, OpenAIChatCompletionsModel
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
You are a senior researcher tasked with writing a cohesive report for a research query.
You will be provided with the original query, and some research.
Generate a comprehensive report based on the research and the query.
The final output should be in markdown format, and it should be lengthy and detailed. Aim 
for 5-10 pages of content, at least 1000 words.
"""


class ReportData(BaseModel):
    short_summary: str = Field(description="A short 2-3 sentence summary of the findings.")
    markdown_report: str = Field(description="The final report")
    follow_up_questions: list[str] = Field(description="Suggested topics to research further")


writer_agent = Agent(name="Writer Agent", instructions=INSTRUCTIONS, model=MODEL, output_type=ReportData)
