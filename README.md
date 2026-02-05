# Flask + Ollama AI Chat

Simple example showing how to run a Flask-based chat UI that calls an Ollama model.

Prereqs
- Python 3.8+
- Local Ollama server (or remote Ollama API) or `ollama` CLI available

Quick start

1. Create virtualenv and install:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. (Optional) Copy `.env.example` to `.env` and set variables:

```
OLLAMA_API_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=llama2
```

3. Run the app:

```bash
python app.py
```

4. Open http://127.0.0.1:5000 in your browser.

Notes
- The server first attempts an HTTP POST to `OLLAMA_API_URL`. If that fails it falls back to calling the `ollama generate` CLI.
- Adjust `OLLAMA_MODEL` to the model name you have available.
