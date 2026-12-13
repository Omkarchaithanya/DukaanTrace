"""Process-local disposable workspaces for the single-user demo server."""

import hashlib
import re
import sqlite3
import tempfile
import uuid
from contextlib import closing
from pathlib import Path

from fastapi import HTTPException, Request, Response

from backend.app.db import get_connection, init_db
from backend.app.ledger.service import reset_and_seed_demo

_storage = tempfile.TemporaryDirectory(prefix="bahi-demo-")
_root = Path(_storage.name)
COOKIE = "bahi_demo_workspace"
_public = {}
_parents = {}


def parent_workspace(path):
    return _parents.get(path)


def is_tamper_copy(path):
    return path in _parents


def public_scope(key):
    return hashlib.sha256(key.encode()).hexdigest() if workspace_path(key) else None


def public_path(scope):
    return _public.get(scope)


def workspace_path(key: str | None) -> Path | None:
    if not key or not re.fullmatch(r"[a-f0-9]{32}", key):
        return None
    path = _root / key
    return path if path.is_file() else None


def populate_tamper_copy(source, destination, merchant_id):
    """Copy a consistent read snapshot. Alter one amount only as it enters the new database."""
    if destination.execute("SELECT 1 FROM merchants LIMIT 1").fetchone():
        raise ValueError("Tamper simulation requires a fresh destination")
    with source, destination:
        source.execute("BEGIN")
        target = source.execute(
            "SELECT entry_id FROM bahi_entries WHERE merchant_id=? ORDER BY seq_no DESC LIMIT 1",
            (merchant_id,),
        ).fetchone()
        if target is None:
            raise ValueError("No entries to simulate")
        destination.execute("BEGIN")
        destination.execute("PRAGMA defer_foreign_keys=ON")
        tables = destination.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        for (table,) in tables:
            rows = source.execute(f'SELECT * FROM "{table}"')
            columns = [col[0] for col in rows.description]
            placeholders = ",".join("?" for _ in columns)
            for row in rows:
                values = list(row)
                if table == "bahi_entries" and row["entry_id"] == target["entry_id"]:
                    pos = columns.index("amount_paise")
                    values[pos] += -1 if values[pos] % 10 == 9 else 1
                destination.execute(f'INSERT INTO "{table}" VALUES ({placeholders})', values)
    return target["entry_id"]


def open_demo(response: Response, source: sqlite3.Connection, merchant_id: str, *, tamper: bool):
    key = uuid.uuid4().hex
    path = _root / key
    init_db(path)
    with closing(get_connection(path)) as copy:
        if tamper:
            _parents[path] = Path(source.execute("PRAGMA database_list").fetchone()["file"])
            entry_id = populate_tamper_copy(source, copy, merchant_id)
        else:
            reset_and_seed_demo(copy, merchant_id)
            entry_id = None
    _public[public_scope(key)] = path
    response.set_cookie(COOKIE, key, httponly=True, samesite="strict", path="/api/v1")
    return entry_id


def workspace_access(request: Request):
    # The demo desktop is trusted only on loopback. Verification is the only
    # API intended for a separately exposed read-only reverse proxy.
    loopback = {"127.0.0.1", "::1", "localhost"}
    peer = request.client.host if request.client else None
    local = peer in loopback and request.url.hostname in loopback
    if peer == "testclient" and request.url.hostname == "testserver":
        local = True
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded and any(ip.strip() not in loopback and ip.strip() != "::ffff:127.0.0.1" for ip in forwarded.split(",")):
        local = False
    if not local or request.headers.get("sec-fetch-site") == "cross-site":
        raise HTTPException(403, "Private evidence requires the local merchant workspace.")
