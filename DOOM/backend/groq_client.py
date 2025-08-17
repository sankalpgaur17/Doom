# backend/groq_client.py
import os
import requests
from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-8b-8192")
# Example base endpoint — check your Groq docs/console for exact base URL / endpoint
GROQ_API_URL = f"https://api.groq.ai/v1/models/{GROQ_MODEL}/chat/completions"

def ask_groq(prompt: str, max_tokens: int = 256, temperature: float = 0.0) -> str:
    """
    Send prompt to GROQ LLM and return text response.
    NOTE: Confirm the exact endpoint & payload shape in Groq docs; this uses a common 'messages' pattern.
    """
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "messages": [
            {"role":"system","content":"You are a helpful data assistant. Answer concisely and include a short explanation followed by any supporting rows."},
            {"role":"user","content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature
    }
    resp = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    j = resp.json()
    # The exact key with the generated text may differ — adapt if needed.
    # Many APIs return something like: {'choices': [{'message': {'content': '...'}}]}
    if "choices" in j and len(j["choices"])>0:
        return j["choices"][0].get("message", {}).get("content", "") or j["choices"][0].get("text","")
    # fallback
    return j.get("output_text") or str(j)
