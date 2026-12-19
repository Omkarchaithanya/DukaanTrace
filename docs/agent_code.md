# DukaanTrace — AI & Agent Code Boundaries (`agent_code.md`)

## Bounded AI Usage
DukaanTrace intentionally avoids unrestricted autonomous agents. AI is confined to **two narrow, auditable roles**:

1. **Grounded Candidate Extraction (`backend/app/perception/llm_reader.py`, `adapters.py`, `grounding.py`, `external.py`):**
   - Receives **PII-redacted** text (capped at `BAHI_EXTERNAL_INFERENCE_MAX_CHARS = 1600`) or an image **only** when `external_inference` consent is explicitly granted and verified immediately before the provider call (`ProviderGate`).
   - Returns structured candidate fields (`amount_paise`, `supplier_name`, `item_summary`, `invoice_date`) and verbatim quotes.
   - `grounding.py` validates model-proposed quotes against the source document; ungrounded quotes are rejected.
2. **Audio Closing Nudge (`backend/app/routers/api.py` `/api/v1/soundbox/tts`):**
   - Sends only a fixed, privacy-safe non-PII status string to Sarvam AI `bulbul:v3` (never amounts, inventory details, or customer data).

## What AI Must Never Do
- **Never** write directly to `bahi_entries` or `bahi_entries`-derived balances.
- **Never** perform rupee/paise arithmetic, Average Clause ratios, or payout calculations.
- **Never** choose, alter, or override Z3 policy rules (`BSUS-DEMO-2026.2`).
- **Never** execute shell commands, SQL, or external network calls from untrusted document text.

## Measurable AI Benchmark (`evals/ai_task_eval.py`)
- Evaluates 9 held-out unfamiliar invoices (`evals/fixtures/held_out_invoices.json`):
  - `no_ai` (regex baseline): **88.9%** field accuracy, **1** silent error (`ho-09`), **55.6%** abstentions.
  - `model_assisted` (Gemini): **94.4%** field accuracy, **0** silent errors, **44.4%** abstentions.
