"""Slice 6: the write transaction must stay short.

A slow provider call must not hold the SQLite write lock, and a concurrent
upload must still be able to commit while the provider is thinking. Idempotency
and consent are re-checked inside the short write transaction, so a duplicate
delivery still produces exactly one candidate.
"""

from __future__ import annotations

import hashlib
import threading
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app import config
from backend.app.db import get_connection, init_db
from backend.app.ledger.service import reset_and_seed_demo
from backend.app.main import create_app
from backend.app.perception.adapters import DemoVisionExtractor
from backend.app.routers import api
from backend.app.routers.api import get_db

MERCHANT = "merch_lakshmi_001"
INVOICE = (
    "Vendor: Blue Wave Logistics\n"
    "Invoice date: 2026-11-28\n"
    "Item description: Palletised detergents\n"
    "Amount payable: INR 32,000.00\n"
)


class SlowProvider:
    """A provider that is slow for one invoice and instant for everything else."""

    def __init__(self, delay: float = 1.5):
        self.delay = delay
        self.started = threading.Event()
        self.calls = 0
        self.slow_calls = 0
        self.lock = threading.Lock()

    def handler(self, request: httpx.Request) -> httpx.Response:
        body = request.content.decode("utf-8", "replace")
        slow = "Palletised detergents" in body
        with self.lock:
            self.calls += 1
            if slow:
                self.slow_calls += 1
        if slow:
            self.started.set()
            time.sleep(self.delay)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": '{"supplier_quote": "BLUE WAVE LOGISTICS"}'
                        }
                    }
                ]
            },
        )


@pytest.fixture()
def slow_client(tmp_path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "write_lock.db"
    monkeypatch.setattr(config, "settings", config.Settings(db_path=db_file))
    init_db(db_file)
    conn = get_connection(db_file)
    reset_and_seed_demo(conn, MERCHANT)
    conn.close()
    app = create_app()

    def _override_db():
        c = get_connection(db_file)
        try:
            yield c
        finally:
            c.close()

    app.dependency_overrides[get_db] = _override_db
    client = TestClient(app)
    client.get("/api/v1/merchant")
    # Third-party inference is allowed, and the provider is deliberately slow.
    client.post(
        "/api/v1/merchant/consent",
        json={"consent_status": "granted", "purpose": "external_inference"},
    )
    return client, db_file


def test_slow_provider_does_not_block_a_concurrent_writer(slow_client, monkeypatch):
    client, db_file = slow_client
    provider = SlowProvider(delay=1.5)
    monkeypatch.setattr(api, "_extractor", DemoVisionExtractor(httpx.MockTransport(provider.handler)))
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    monkeypatch.setenv("BAHI_LLM", "live")

    raw = INVOICE.encode("utf-8")
    slow_result: dict = {}

    def slow_upload():
        slow_result["response"] = client.post(
            "/api/v1/evidence/upload",
            data={
                "idempotency_key": "slow-provider",
                "payload_hash": hashlib.sha256(raw).hexdigest(),
            },
            files={"file": ("slow.txt", raw, "text/plain")},
        )

    worker = threading.Thread(target=slow_upload)
    worker.start()
    assert provider.started.wait(timeout=10), "the provider call never started"

    # While the provider is still thinking, another writer must be able to commit.
    other = b"Vendor: Other Supplier\nAmount payable: INR 1,000.00\n"
    started = time.perf_counter()
    concurrent = client.post(
        "/api/v1/evidence/upload",
        data={
            "idempotency_key": "concurrent-writer",
            "payload_hash": hashlib.sha256(other).hexdigest(),
        },
        files={"file": ("other.txt", other, "text/plain")},
    )
    elapsed = time.perf_counter() - started
    assert concurrent.status_code == 200, concurrent.text
    assert elapsed < provider.delay, (
        f"the concurrent write waited {elapsed:.2f}s for the provider call"
    )

    worker.join(timeout=30)
    assert slow_result["response"].status_code == 200, slow_result["response"].text
    assert provider.slow_calls == 1

    conn = get_connection(db_file)
    try:
        receipts = conn.execute("SELECT COUNT(*) FROM upload_receipts").fetchone()[0]
        candidates = conn.execute("SELECT COUNT(*) FROM extracted_candidates").fetchone()[0]
        assert receipts == 2
        assert candidates == 2
    finally:
        conn.close()


def test_duplicate_delivery_during_a_slow_provider_still_posts_once(slow_client, monkeypatch):
    client, db_file = slow_client
    provider = SlowProvider(delay=1.2)
    monkeypatch.setattr(api, "_extractor", DemoVisionExtractor(httpx.MockTransport(provider.handler)))
    monkeypatch.setenv("XAI_API_KEY", "test-only")
    monkeypatch.setenv("BAHI_LLM", "live")

    raw = INVOICE.encode("utf-8")
    form = {
        "idempotency_key": "same-key",
        "payload_hash": hashlib.sha256(raw).hexdigest(),
    }
    responses: list = []

    def upload():
        responses.append(
            client.post(
                "/api/v1/evidence/upload",
                data=form,
                files={"file": ("same.txt", raw, "text/plain")},
            )
        )

    first = threading.Thread(target=upload)
    first.start()
    assert provider.started.wait(timeout=10)
    second = threading.Thread(target=upload)
    second.start()
    first.join(timeout=30)
    second.join(timeout=30)

    assert len(responses) == 2
    assert all(r.status_code == 200 for r in responses), [r.text for r in responses]
    bodies = [r.json() for r in responses]
    assert bodies[0]["candidate_id"] == bodies[1]["candidate_id"]
    assert sorted(body.get("replayed", False) for body in bodies) == [False, True]

    conn = get_connection(db_file)
    try:
        assert conn.execute(
            "SELECT COUNT(*) FROM upload_receipts WHERE idempotency_key='same-key'"
        ).fetchone()[0] == 1
        assert conn.execute(
            "SELECT COUNT(*) FROM extracted_candidates WHERE candidate_id=?",
            (bodies[0]["candidate_id"],),
        ).fetchone()[0] == 1
    finally:
        conn.close()
