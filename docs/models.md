# DukaanTrace — AI, OCR & Solver Models (`models.md`)

| Component | Model / Engine | Mode | Purpose |
|---|---|---|---|
| **Client Image OCR** | `tesseract.js` (`@tesseract.js-data/eng`) | Local / Offline | Reads printed English text from uploaded PNG/JPEG bills in the browser. |
| **Voice Dictation** | Browser Web Speech API (`SpeechRecognition`) | Browser-native | Transcribes `hi-IN` / `kn-IN` speech into the Voice Draft box before parsing. |
| **Gemini Vision & Text** | Google Gemini (`gemini-2.5-flash` via `llm_reader.py`) | Opt-in (`external_inference`) | Extracts grounded invoice quotes from uploaded bill images or redacted text. |
| **xAI Grok Reader** | `grok-4-fast` (configurable via `BAHI_LLM_MODEL`) | Opt-in (`external_inference`) | Optional quote extraction from redacted invoice text. |
| **Sarvam Soundbox TTS** | Sarvam AI `bulbul:v3` (`en-IN`) | Optional (`SARVAM_API_KEY`) | Generates privacy-safe Soundbox closing nudge WAV audio (falls back to `speechSynthesis`). |
| **Policy Verifier** | `z3-solver` (SMT) | Local / Deterministic | Evaluates `BSUS-DEMO-2026.2` rules in integer paise with `UNSAT` counterexample proofs. |
