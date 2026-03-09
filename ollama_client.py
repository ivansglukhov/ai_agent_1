import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
#MODEL = "gemma3:4b"
#MODEL = "deepseek-v3.1:671b-cloud"
MODEL = "deepseek-r1:8b"


def ask_ollama(prompt):

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }

    r = requests.post(OLLAMA_URL, json=payload)

    if r.status_code != 200:
        return "Ollama error"

    return r.json()["response"]