# DukaanTrace — Environment Variables Reference (`env.template.md`)

Copy `.env.example` to `.env` in the repository root. Never commit `.env` or real API keys.

| Variable | Default | Description |
|---|---|---|
| `BAHI_DB_PATH` | `data/bahi_sakshi.db` | Path to the SQLite ledger database. |
| `BAHI_VERIFICATION_ORIGIN` | *(empty)* | Optional public/LAN origin used in Counterfoil QR verification links. |
| `BAHI_APPROVAL_TTL_SECONDS` | `600` | Lifetime (seconds) of server-side dossier export/queue permits. |
| `BAHI_EXTERNAL_INFERENCE_MAX_CHARS` | `1600` | Maximum redacted characters sent to any external text LLM. |
| `BAHI_LLM` | `live` | Set to `off` to force offline-only parsing even if keys exist. |
| `GEMINI_API_KEY` | *(unset)* | Optional Google Gemini API key (used only when `external_inference` consent is granted). |
| `SARVAM_API_KEY` | *(unset)* | Optional Sarvam AI API key for `bulbul:v3` Soundbox TTS and optional text extraction. |
| `XAI_API_KEY` | *(unset)* | Optional xAI Grok API key (used only when `external_inference` consent is granted). |
| `BAHI_LLM_MODEL` | `grok-4-fast` | Model override for the xAI adapter. |
| `BAHI_WEBHOOK_SECRET` | *(unset)* | Optional HMAC-SHA256 secret for `X-Paytm-Signature` webhook verification; sandbox mode runs when unset. |
