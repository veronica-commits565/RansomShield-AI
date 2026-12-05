import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)


def gemini_status():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return {"configured": bool(key), "model": os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            "provider": "Gemini" if key else "Offline guidance"}


def generate_response(prompt):
    status = gemini_status()
    if not status["configured"]:
        return None, "GEMINI_API_KEY is not configured. Offline guidance is active."
    try:
        from google import genai
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY").strip())
        response = client.models.generate_content(model=status["model"], contents=prompt)
        answer = getattr(response, "text", None)
        if not answer:
            return None, "Gemini returned an empty response."
        return answer, None
    except Exception as exc:
        return None, f"Gemini request failed ({type(exc).__name__}). Offline guidance is active. Check the key, model name and network connection."
