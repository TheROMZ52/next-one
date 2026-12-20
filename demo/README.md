# One Next — API-backed chat demo

This is the first usable product layer for One Next. It provides a Persian RTL chat UI and a small FastAPI backend that forwards requests to an OpenAI-compatible chat-completions endpoint.

It does **not** train or fine-tune a model. The provider and model are configured on the server, so API credentials are never sent to the browser.

## Run locally

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r demo/requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Set these environment variables before starting the server:

- `OPENAI_BASE_URL`: API root, ending in `/v1` for standard OpenAI-compatible services.
- `OPENAI_API_KEY`: secret API key.
- `MODEL_ID`: exact model identifier supported by that provider.

Then run:

```bash
uvicorn app:app --app-dir demo --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

For PowerShell, set variables for the current terminal with `$env:OPENAI_BASE_URL="..."`, `$env:OPENAI_API_KEY="..."`, and `$env:MODEL_ID="..."`.

## API

- `GET /api/health`: reports whether provider settings are present (never returns secrets).
- `POST /api/chat`: accepts a list of user/assistant messages and returns the model answer.

## Safety and deployment notes

- Never commit a real API key or put it in frontend JavaScript.
- Add authentication, rate limiting, request logging with secret redaction, and usage limits before making this demo public.
- Use HTTPS and a trusted provider. Do not expose this development server directly to the public internet.
- Provider compatibility varies; use a service that implements `POST /chat/completions`.
