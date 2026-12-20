# One Next — API-backed chat demo

Persian RTL chat UI with an `aiohttp` backend and an OpenAI-compatible provider API. It does not train a model; provider credentials remain server-side.

## Free local demo

```bash
python -m pip install -r demo/requirements.txt
DEMO_MODE=1 python demo/app.py
```

Open `http://127.0.0.1:8000`. PowerShell: set `$env:DEMO_MODE="1"` before running the app.

## Hosted OpenRouter model

Set these variables on the server (never in browser JavaScript):

- `DEMO_MODE=0`
- `OPENAI_BASE_URL=https://openrouter.ai/api/v1`
- `OPENAI_API_KEY`: a valid OpenRouter key, stored as a secret.
- `MODEL_ID=openrouter/free`

The free router selects an eligible free model, so the actual model can vary between requests. The API response and chat UI display the actual model returned by the provider. Free model availability, rate limits, and account eligibility can change; check OpenRouter's current terms and limits. Never add paid credits or enable paid models unless the account owner has explicitly approved that.

## Diagnostics and Markdown

- `GET /api/health` reports configuration presence and selected provider without exposing secrets.
- `POST /api/chat` returns `model`, `requested_model`, provider, optional usage and request ID.
- Provider errors have stable codes: authentication, forbidden/security policy, payment/credit, rate limit, timeout, DNS/network, TLS, and upstream errors.
- The UI renders a small safe Markdown subset (paragraphs, bold, italic, inline/fenced code, and lists). It escapes HTML before rendering.

## Security

Never commit an API key or put it in frontend code. Add authentication, rate limiting, and usage caps before public deployment. Use HTTPS and do not expose this development server directly to the public internet.
