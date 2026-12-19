# DukaanTrace — Dependency Inventory (`dependency.md`)

## Backend Python Dependencies (`.venv`)
| Package | Purpose |
|---|---|
| `fastapi` | REST API framework & static SPA serving |
| `uvicorn` | ASGI server (`127.0.0.1:8008`) |
| `pydantic` | Request/response schema validation |
| `z3-solver` | Deterministic SMT policy evaluation & `UNSAT` counterexample proofs |
| `pypdf` | PDF text extraction & stream inspection in quarantine |
| `reportlab` | Server-side PDF evidence dossier generation |
| `python-multipart` | Multipart file upload handling |
| `httpx` | Outbound calls to Gemini / Grok / Sarvam APIs & FastAPI `TestClient` |
| `python-dotenv` | Loads `.env` server-side configuration |
| `pytest` | Backend unit & integration test runner |
| `imageio-ffmpeg` | Optional local tool used to encode demo MP4 videos |

## Frontend Node Dependencies (`frontend/package.json`)
| Package | Purpose |
|---|---|
| `react`, `react-dom` (`^19.1.0`) | UI rendering |
| `typescript`, `vite`, `@vitejs/plugin-react` | Type-checking & production bundling |
| `tailwindcss`, `@tailwindcss/vite` | Styling system |
| `framer-motion` | UI transitions & Disaster Replay animations |
| `lucide-react` | Outline iconography |
| `qrcode.react` | Counterfoil verification QR code rendering |
| `tesseract.js`, `@tesseract.js-data/eng` | Client-side offline English OCR |
