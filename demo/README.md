# One Next — API-backed chat demo

This is the first usable product layer for One Next. It provides a Persian RTL chat UI and a small `aiohttp` backend that forwards requests to an OpenAI-compatible chat-completions endpoint.

It does **not** train or fine-tune a model. The provider and model are configured on the server, so API credentials are never sent to the browser.

## Run locally without a provider (free demo mode)

Install the single runtime dependency:

```bash
python -m pip install -r demo/requirements.txt
```

Set `DEMO_MODE=1` and start the server:

Termux / Linux / macOS:

```bash
DEMO_MODE=1 python demo/app.py
```

PowerShell:

```powershell
$env:DEMO_MODE="1"
python demo/app.py
```

Open `http://127.0.0.1:8000`.

## Run with a hosted model

Set `DEMO_MODE=0`, then configure these environment variables before starting the server:

- `OPENAI_BASE_URL`: Hugging Face router base URL: `https://router.huggingface.co/v1`.
- `OPENAI_API_KEY`: a Hugging Face access token with the minimum permissions required for inference. Keep it server-side; never paste it into chat or commit it. Provider requests may incur usage charges.
- `MODEL_ID`: `Qwen/Qwen3.5-9B` (availability and provider pricing can change).

Then run `python demo/app.py`.

## API

- `GET /api/health`: reports whether provider settings are present (never returns secrets).
- `POST /api/chat`: accepts a list of user/assistant messages and returns the model answer.
- `GET /static/...`: serves frontend assets.

The API validates message roles, message count and payload sizes. The last message must be from the user.

## Safety and deployment notes

- Never commit a real API key or put it in frontend JavaScript.
- Add authentication, distributed rate limiting, and usage limits before making this demo public.
- Use HTTPS and a trusted provider. Do not expose this development server directly to the public internet.
- Hugging Face Inference Providers may bill for provider usage. Check current prices before enabling a real token. The hosted model is temporary and is not the One Next model.
