# One Next — API-backed chat demo

This is the first usable product layer for One Next. It provides a Persian RTL chat UI and a small FastAPI backend that forwards requests to an Hugging Face Inference Providers chat-completions endpoint.

It does **not** train or fine-tune a model. The provider and model are configured on the server, so API credentials are never sent to the browser.

## Run locally without a provider (free demo mode)

Set `DEMO_MODE=1`. The backend returns a clearly labeled mock response and makes no external API request. No token or provider account is needed for this UI/API smoke test.

PowerShell:

```powershell
$env:DEMO_MODE="1"
uvicorn app:app --app-dir demo --host 127.0.0.1 --port 8000
```

Linux/macOS:

```bash
DEMO_MODE=1 uvicorn app:app --app-dir demo --host 127.0.0.1 --port 8000
```

## Run with a hosted model

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r demo/requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

Set `DEMO_MODE=0`, then set these environment variables before starting the server:

- `OPENAI_BASE_URL`: Hugging Face router base URL: `https://router.huggingface.co/v1`.
- `OPENAI_API_KEY`: a Hugging Face access token with the minimum permissions required for inference. Keep it server-side; never paste it into chat or commit it. Provider requests may incur usage charges.
- `MODEL_ID`: `Qwen/Qwen3.5-9B` (currently listed with Inference Providers; availability and provider pricing can change).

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
- Hugging Face routes chat requests through its Inference Providers network. Provider usage can be billed; check the current price before enabling a real token. The Qwen3.5-9B model card lists 201 supported languages and three inference providers at the time this demo was prepared. This is a temporary hosted model, not the One Next model.
