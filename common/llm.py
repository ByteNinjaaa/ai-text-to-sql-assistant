
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API credentials from .env
load_dotenv()

# Read Gemini configuration
api_key = os.getenv("LLM_API_KEY")
base_url = os.getenv("LLM_BASE_URL")
model = os.getenv("LLM_MODEL")

# Check configuration
if not api_key:
    raise ValueError("LLM_API_KEY is missing from .env")

# Create AI client
client = OpenAI(
    api_key=api_key,
    base_url=base_url
)


def ask_llm(prompt):
    """Send a prompt to Gemini and return its response."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content
