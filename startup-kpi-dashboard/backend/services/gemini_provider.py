import os
import time
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


def call_gemini(system_prompt: str, user_content: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not configured")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_prompt,
    )

    for attempt in range(2):
        try:
            response = model.generate_content(user_content)
            return {
                "content": response.text,
                "provider": "gemini",
                "model": model_name,
            }
        except Exception as e:
            if "429" in str(e) and attempt == 0:
                time.sleep(2)
                continue
            raise
    raise Exception("Gemini rate limited after retry")
