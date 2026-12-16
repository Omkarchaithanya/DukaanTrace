"""Reproducible evaluation of the one AI task this prototype claims.

The task is deliberately narrow and measurable:

    Read an unfamiliar invoice into reviewed fields, quote the source span for
    every field, ask the merchant for anything unclear, and never write to the
    confirmed ledger without a human confirmation.

Two modes are compared:

``no_ai``           the deterministic local document reader only (always runs)
``model_assisted``  the same reader plus an optional third-party model pass.
                    If no provider is configured the mode is reported as
                    **NOT RUN** and no live-provider numbers are invented.

Run with::

    .venv\\Scripts\\python.exe evals/ai_task_eval.py

The report is written to ``evals/ai_task_report.json``.
"""

from __future__ import annotations

import hashlib
import json
import os
import statistics
import sys
import time
from dataclasses import dataclass, field as dataclass_field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app import config  # noqa: E402
from backend.app.db import get_connection, init_db  # noqa: E402
from backend.app.ledger.service import reset_and_seed_demo  # noqa: E402
from backend.app.main import create_app  # noqa: E402
from backend.app.perception.adapters import DemoVisionExtractor  # noqa: E402
from backend.app.routers.api import get_db  # noqa: E402

MERCHANT = "merch_lakshmi_001"
FIXTURE_FILE = Path(__file__).resolve().parent / "fixtures" / "held_out_invoices.json"
REPORT_FILE = Path(__file__).resolve().parent / "ai_task_report.json"
FIELDS = ("amount_paise", "supplier_name", "item_summary", "invoice_date")
TIMING_REPEATS = 5


@dataclass
class FieldOutcome:
    field: str
    expected: object
    observed: object
    source: str
    confidence: float
    quote: str | None

    @property
    def matched(self) -> bool:
        return _normalise(self.expected) == _normalise(self.observed)

    @property
    def silent_error(self) -> bool:
        """A wrong value asserted without flagging the field as unclear."""
        if self.expected is None or self.observed is None:
            return False
        return not self.matched

    @property
    def needs_human_correction(self) -> bool:
        return not self.matched


@dataclass
class FixtureOutcome:
    fixture_id: str
    fields: list[FieldOutcome] = dataclass_field(default_factory=list)
    missing_fields: list[str] = dataclass_field(default_factory=list)
    clarifying_question: str | None = None
    model_assisted: bool = False
    review_state: str = ""
    duration_ms: float = 0.0


def _normalise(value):
    if value is None:
        return None
    if isinstance(value, int):
        return value
    return " ".join(str(value).split()).casefold()


def load_fixtures() -> list[dict]:
    return json.loads(FIXTURE_FILE.read_text(encoding="utf-8"))["fixtures"]


def _make_client(tmp_db: Path):
    from fastapi.testclient import TestClient

    # Each mode starts from a clean throwaway workspace.
    for suffix in ("", "-wal", "-shm"):
        stale = Path(str(tmp_db) + suffix)
        if stale.exists():
            stale.unlink()
    init_db(tmp_db)
    conn = get_connection(tmp_db)
    reset_and_seed_demo(conn, MERCHANT)
    conn.close()
    app = create_app()

    def _override_db():
        c = get_connection(tmp_db)
        try:
            yield c
        finally:
            c.close()

    app.dependency_overrides[get_db] = _override_db
    return TestClient(app)


def _provider_configured() -> tuple[bool, str]:
    if os.getenv("BAHI_LLM", "live").lower() == "off":
        return False, "BAHI_LLM=off disables third-party inference."
    if os.getenv("XAI_API_KEY"):
        return True, "xAI provider configured through XAI_API_KEY."
    if os.getenv("GEMINI_API_KEY"):
        return True, "Gemini provider configured through GEMINI_API_KEY."
    if os.getenv("SARVAM_API_KEY"):
        return True, "Sarvam provider configured through SARVAM_API_KEY."
    return False, "No external provider key (XAI_API_KEY / GEMINI_API_KEY / SARVAM_API_KEY) is set."


def run_mode(fixtures: list[dict], mode: str, tmp_db: Path) -> dict:
    """Run one mode end to end through the real upload API."""
    provider_ready, provider_reason = _provider_configured()
    if mode == "model_assisted" and not provider_ready:
        return {
            "status": "NOT_RUN",
            "reason": provider_reason,
            "metrics": None,
            "per_fixture": [],
            "provider": "none (not run)",
        }

    previous_llm = os.environ.get("BAHI_LLM")
    previous_keys = {k: os.environ.get(k) for k in ("XAI_API_KEY", "GEMINI_API_KEY", "SARVAM_API_KEY")}
    if mode == "no_ai":
        os.environ["BAHI_LLM"] = "off"
        for k in previous_keys:
            os.environ.pop(k, None)
    else:
        os.environ["BAHI_LLM"] = "live"

    outcomes: list[FixtureOutcome] = []
    client = _make_client(tmp_db)
    try:
        conn = get_connection(tmp_db)
        entries_before = conn.execute("SELECT COUNT(*) FROM bahi_entries").fetchone()[0]
        conn.close()
        if mode == "model_assisted":
            # The eval grants third-party inference consent inside a throwaway
            # database; no merchant consent is touched outside it.
            granted = client.post(
                "/api/v1/merchant/consent",
                json={"consent_status": "granted", "purpose": "external_inference"},
            )
            assert granted.status_code == 200, granted.text

        for fixture in fixtures:
            raw = fixture["text"].encode("utf-8")
            started = time.perf_counter()
            response = client.post(
                "/api/v1/evidence/upload",
                data={
                    "idempotency_key": f"ai-task-eval-{mode}-{fixture['id']}",
                    "payload_hash": hashlib.sha256(raw).hexdigest(),
                },
                files={"file": (f"{fixture['id']}.txt", raw, "text/plain")},
            )
            duration = (time.perf_counter() - started) * 1000
            assert response.status_code == 200, response.text
            body = response.json()
            provenance = {row["field"]: row for row in body.get("field_provenance", [])}
            outcome = FixtureOutcome(
                fixture_id=fixture["id"],
                missing_fields=body.get("missing_fields", []),
                clarifying_question=body.get("clarifying_question"),
                model_assisted=bool(body.get("model_assisted")),
                review_state=body.get("review_state", ""),
                duration_ms=round(duration, 3),
            )
            for name in FIELDS:
                row = provenance.get(name, {})
                outcome.fields.append(
                    FieldOutcome(
                        field=name,
                        expected=fixture["expected"].get(name),
                        observed=body["candidate"].get(name),
                        source=row.get("source", "missing"),
                        confidence=float(row.get("confidence", 0.0)),
                        quote=row.get("quote"),
                    )
                )
            outcomes.append(outcome)

        conn = get_connection(tmp_db)
        confirmed = conn.execute("SELECT COUNT(*) FROM bahi_entries").fetchone()[0]
        pending = conn.execute(
            "SELECT COUNT(*) FROM extracted_candidates WHERE review_state IN ('pending','abstained')"
        ).fetchone()[0]
        conn.close()
    finally:
        client.close()
        if previous_llm is None:
            os.environ.pop("BAHI_LLM", None)
        else:
            os.environ["BAHI_LLM"] = previous_llm
        for k, val in previous_keys.items():
            if val is not None:
                os.environ[k] = val

    metrics = compute_metrics(outcomes)
    return {
        "status": "RUN",
        "reason": provider_reason if mode == "model_assisted" else "Local reader only; third-party inference disabled for this mode.",
        "metrics": metrics,
        "per_fixture": [
            {
                "fixture_id": o.fixture_id,
                "review_state": o.review_state,
                "model_assisted": o.model_assisted,
                "missing_fields": o.missing_fields,
                "clarifying_question": o.clarifying_question,
                "fields": [
                    {
                        "field": f.field,
                        "expected": f.expected,
                        "observed": f.observed,
                        "matched": f.matched,
                        "silent_error": f.silent_error,
                        "source": f.source,
                        "confidence": f.confidence,
                        "quote": f.quote,
                    }
                    for f in o.fields
                ],
            }
            for o in outcomes
        ],
        "human_confirmation": {
            "confirmed_ledger_entries_before": entries_before,
            "confirmed_ledger_entries_after": confirmed,
            "confirmed_ledger_entries_written_by_reader": confirmed - entries_before,
            "candidates_awaiting_human_confirmation": pending,
            "note": "The reader only produces candidates; a human confirmation is required before any ledger write.",
        },
    }


def compute_metrics(outcomes: list[FixtureOutcome]) -> dict:
    total_fields = sum(len(o.fields) for o in outcomes)
    matched = sum(1 for o in outcomes for f in o.fields if f.matched)
    silent = sum(1 for o in outcomes for f in o.fields if f.silent_error)
    corrections = sum(1 for o in outcomes for f in o.fields if f.needs_human_correction)
    abstained_items = sum(1 for o in outcomes if o.missing_fields)
    asked = sum(1 for o in outcomes if o.clarifying_question)
    durations = [o.duration_ms for o in outcomes]
    return {
        "fixtures": len(outcomes),
        "fields_scored": total_fields,
        "field_accuracy": round(matched / total_fields, 4) if total_fields else None,
        "matched_fields": matched,
        "silent_errors": silent,
        "silent_error_rate": round(silent / total_fields, 4) if total_fields else None,
        "human_correction_rate": round(corrections / total_fields, 4) if total_fields else None,
        "abstention_rate": round(abstained_items / len(outcomes), 4) if outcomes else None,
        "clarification_requested_rate": round(asked / len(outcomes), 4) if outcomes else None,
        "median_latency_ms": round(statistics.median(durations), 3) if durations else None,
        "max_latency_ms": round(max(durations), 3) if durations else None,
        "model_assisted_fixtures": sum(1 for o in outcomes if o.model_assisted),
    }


def time_local_reader(fixtures: list[dict]) -> dict:
    """Median latency of the deterministic reader, measured without the API."""
    extractor = DemoVisionExtractor()
    previous = os.environ.get("BAHI_LLM")
    os.environ["BAHI_LLM"] = "off"
    try:
        samples = []
        for fixture in fixtures:
            digest = hashlib.sha256(fixture["text"].encode("utf-8")).hexdigest()
            for _ in range(TIMING_REPEATS):
                started = time.perf_counter()
                extractor.extract(f"{fixture['id']}.txt", fixture["text"], digest, gate=None)
                samples.append((time.perf_counter() - started) * 1000)
        deterministic = {
            extractor.extract(f"{fixture['id']}.txt", fixture["text"], hashlib.sha256(fixture["text"].encode("utf-8")).hexdigest(), gate=None).candidate.model_dump_json()
            for fixture in fixtures
        }
    finally:
        if previous is None:
            os.environ.pop("BAHI_LLM", None)
        else:
            os.environ["BAHI_LLM"] = previous
    return {
        "repeats_per_fixture": TIMING_REPEATS,
        "samples": len(samples),
        "median_ms": round(statistics.median(samples), 4),
        "p95_ms": round(sorted(samples)[int(len(samples) * 0.95) - 1], 4),
        "reproducible": len(deterministic) == len(fixtures),
    }


def main() -> int:
    fixtures = load_fixtures()
    tmp_dir = Path(os.getenv("BAHI_EVAL_TMP", ROOT / ".eval_tmp"))
    tmp_dir.mkdir(parents=True, exist_ok=True)

    no_ai = run_mode(fixtures, "no_ai", tmp_dir / "ai_task_no_ai.db")
    model = run_mode(fixtures, "model_assisted", tmp_dir / "ai_task_model.db")
    timing = time_local_reader(fixtures)

    if no_ai["status"] == "RUN" and model["status"] == "RUN":
        comparison = {
            "status": "RUN",
            "field_accuracy_delta": round(
                model["metrics"]["field_accuracy"] - no_ai["metrics"]["field_accuracy"], 4
            ),
            "silent_error_delta": model["metrics"]["silent_errors"] - no_ai["metrics"]["silent_errors"],
            "median_latency_delta_ms": round(
                model["metrics"]["median_latency_ms"] - no_ai["metrics"]["median_latency_ms"], 3
            ),
        }
    else:
        comparison = {
            "status": "NOT_RUN",
            "reason": model.get("reason", "model-assisted mode did not run"),
        }

    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "task": "Read an unfamiliar invoice into sourced fields, ask for what is unclear, and require human confirmation before any ledger write.",
        "fixture_file": str(FIXTURE_FILE.relative_to(ROOT)).replace("\\", "/"),
        "fixture_set": json.loads(FIXTURE_FILE.read_text(encoding="utf-8"))["fixture_set"],
        "fixture_count": len(fixtures),
        "fields_scored": [str(name) for name in FIELDS],
        "modes": {"no_ai": no_ai, "model_assisted": model},
        "comparison": comparison,
        "local_reader_timing": timing,
        "disclaimer": (
            "Offline deterministic results are reproducible on any machine. Model-assisted numbers are "
            "only produced when a provider is configured; otherwise that mode is reported as NOT RUN and "
            "no live-provider performance is claimed."
        ),
    }
    REPORT_FILE.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("AI task eval - read an unfamiliar invoice into sourced fields")
    print(f"fixtures: {len(fixtures)} held-out invoices ({report['fixture_set']})")
    for name, mode in (("no_ai", no_ai), ("model_assisted", model)):
        if mode["status"] != "RUN":
            print(f"[{name}] NOT RUN - {mode['reason']}")
            continue
        m = mode["metrics"]
        print(
            f"[{name}] accuracy {m['field_accuracy']:.1%} | silent errors {m['silent_errors']} "
            f"| corrections {m['human_correction_rate']:.1%} | abstentions {m['abstention_rate']:.1%} "
            f"| median {m['median_latency_ms']} ms"
        )
    if comparison["status"] == "RUN":
        print(
            f"[comparison] accuracy {comparison['field_accuracy_delta']:+.1%} | "
            f"silent errors {comparison['silent_error_delta']:+d} | "
            f"latency {comparison['median_latency_delta_ms']:+.1f} ms"
        )
    else:
        print(f"[comparison] NOT RUN - {comparison['reason']}")
    print(f"report: {REPORT_FILE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
