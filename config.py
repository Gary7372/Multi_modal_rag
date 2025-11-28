import os
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# Ensure you have GROQ_API_KEY in your .env file
def get_groq_llm(temperature=0.0):
    return ChatGroq(
        model_name="meta-llama/llama-4-scout-17b-16e-instruct",
        temperature=temperature,
        max_tokens=4096
    )