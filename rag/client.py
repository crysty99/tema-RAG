import os
from typing import Optional
from dotenv import load_dotenv
from openai import OpenAI

_client: Optional[OpenAI] = None

def get_client() -> OpenAI:
    global _client
    if _client is None:
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Lipsește OPENAI_API_KEY. Pune cheia în .env sau ca variabilă de mediu."
            )
        _client = OpenAI(api_key=api_key)
    return _client