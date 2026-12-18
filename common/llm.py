import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# Load local .env variables
load_dotenv()


def get_config(key):
    """Read configuration from local environment or Streamlit secrets."""
    value = os.getenv(key)

    if value:
        return value

    try:
        return st.secrets.get(key)
    except Exception:
        return None


# Read configuration
api_key = get_config("LLM_API_KEY")
base_url = get_config("LLM_BASE_URL")
model = get_config("LLM_MODEL")

if not api_key:
    raise ValueError("LLM_API_KEY is missing.")

if not base_url:
    raise ValueError("LLM_BASE_URL is missing.")

if not model:
    raise ValueError("LLM_MODEL is missing.")

# Initialize Gemini-compatible client
client = OpenAI(
    api_key=api_key,
    base_url=base_url
)


def ask_llm(prompt):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content
