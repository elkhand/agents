from agents import Agent, function_tool, ModelSettings, OpenAIChatCompletionsModel
from openai import AsyncOpenAI
from messenger import send_email, push, USE_EMAIL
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


settings = ModelSettings(tool_choice="required")

@function_tool
def send_email_tool(subject: str, text_body: str, html_body: str) -> str:
    """
    Send out an email with the given subject and body
    
    Args:
        subject: The subject of the email
        text_body: The body of the email as plain text
        html_body: The HTML body of the email
    """
    try:
        if USE_EMAIL:
            send_email(subject, text_body, html_body)
        else:
            push(f"Subject: {subject}\n\n{text_body}")
    except Exception as e:
        print(f"Email failed: {e}")
        return f"Email failed: {e}"
    return "Email sent successfully"


INSTRUCTIONS = """
You are provided with a detailed report. Use your tool to send an email, converting the report into
a clean, well presented HTML email with an appropriate subject line.
Then reply with one sentence that says whether the email was sent, and include any error.
"""

email_agent = Agent(name="Email Agent", instructions=INSTRUCTIONS, tools=[send_email_tool], model=MODEL, model_settings=settings)