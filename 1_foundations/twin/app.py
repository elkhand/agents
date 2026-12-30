import os

from openai import OpenAI
from context import TWIN_SYSTEM_PROMPT
from tools import tools, handle_tool_calls
from styles import CSS, JS, EXAMPLES
from dotenv import load_dotenv
import gradio as gr

load_dotenv(override=True)

# Local Splash by default when USE_SPLASH=1 (OpenAI-compatible endpoint);
# otherwise the original OpenAI model. See README.md.
USE_SPLASH = os.getenv("USE_SPLASH", "") == "1"
if USE_SPLASH:
    MODEL_NAME = os.getenv("SPLASH_MODEL", "unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0")
    openai = OpenAI(
        base_url=os.getenv("SPLASH_BASE_URL", "http://127.0.0.1:8000/v1"),
        api_key=os.getenv("SPLASH_API_KEY", "local"),
    )
else:
    MODEL_NAME = "gpt-5.4-mini"
    openai = OpenAI()

system = [{"role": "system", "content": TWIN_SYSTEM_PROMPT}]


def chat(message, history):
    messages = system + history + [{"role": "user", "content": message}]
    response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    while response.choices[0].finish_reason == "tool_calls":
        message = response.choices[0].message
        tool_calls = message.tool_calls
        results = handle_tool_calls(tool_calls)
        messages.append(message)
        messages.extend(results)
        response = openai.chat.completions.create(model=MODEL_NAME, messages=messages, tools=tools)
    return response.choices[0].message.content


if __name__ == "__main__":
    gr.ChatInterface(
        chat,
        examples=EXAMPLES,
        cache_examples=False,
        title="Digital Twin",
        description="Talk to my AI twin about my career",
        chatbot=gr.Chatbot(show_label=False),
    ).launch(css=CSS, js=JS, theme=gr.themes.Base())
