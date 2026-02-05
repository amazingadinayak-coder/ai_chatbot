import os
import subprocess
import requests
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)


def call_ollama(prompt: str) -> str:
    try:
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "max_tokens": 512,
            "temperature": 0.7,
        }
        resp = requests.post(OLLAMA_API_URL, json=payload, timeout=60)
        if resp.ok:
            try:
                data = resp.json()
                if isinstance(data, dict):
                    if "text" in data:
                        return data["text"]
                    if "results" in data:
                        parts = []
                        for item in data["results"]:
                            if isinstance(item, dict):
                                content = item.get("content") or item.get("text")
                                if content:
                                    parts.append(content)
                        if parts:
                            return "".join(parts)
                return resp.text
            except ValueError:
                return resp.text
        # fallthrough to CLI on non-OK
    except Exception:
        pass

    # Fallback to `ollama` CLI if available — try multiple command variants
    try:
        cli_cmds = [
            ["ollama", "generate", OLLAMA_MODEL, prompt],
            ["ollama", "run", OLLAMA_MODEL, prompt],
            ["ollama", "run", OLLAMA_MODEL, "--prompt", prompt],
            ["ollama", "chat", OLLAMA_MODEL, "--prompt", prompt],
        ]
        last_completed = None
        for cmd in cli_cmds:
            try:
                completed = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            except FileNotFoundError:
                return "Ollama CLI not found and HTTP API unavailable"
            last_completed = completed
            if completed.returncode == 0:
                out = (completed.stdout or completed.stderr or "").strip()
                return out
        # none succeeded
        if last_completed is not None:
            return (last_completed.stderr or last_completed.stdout or "ollama CLI failed").strip()
        return "ollama CLI failed (no output)"
    except Exception as exc:
        return f"Failed to call Ollama: {exc}"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    if not message:
        return jsonify({"error": "missing message"}), 400
    prompt = f"User: {message}\nAssistant:"
    reply = call_ollama(prompt)
    return jsonify({"reply": reply})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
