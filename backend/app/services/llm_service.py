import os

from fastapi import HTTPException

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.2-1b-preview"
)

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")


# Initialize Groq hosted LLM
llm = ChatGroq(
    model=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY,
    temperature=0,
    max_tokens=512
)


async def generate_answer(prompt: str) -> str:
    """
    Generate an answer using Groq hosted inference.
    """

    try:
        response = await llm.ainvoke(prompt)

        return response.content

    except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"An error occurred while generating the answer: {str(e)}"
            )
