"""Consent gate and payload minimisation for third-party model calls.

The provider gate is deliberately separate from the extractor's parsing logic:

* ``enabled`` mirrors an explicit, purpose-specific consent decision.
* ``recheck`` is called *immediately before* any network request, so a consent
  revoked while an upload is being prepared never reaches the provider. A raising
  or false recheck fails closed.
* ``minimize_provider_payload`` removes blank/duplicate/separator lines, collapses
  whitespace and caps the character budget before the text leaves the process.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

MAX_PROVIDER_CHARS = 1600
_SEPARATOR_CHARS = set("-=_*#.~ \t")
_MIN_TAIL_CHARS = 24


def minimize_provider_payload(text: str, max_chars: int = MAX_PROVIDER_CHARS) -> str:
    """Return a bounded, de-duplicated view of already-redacted invoice text."""
    if not text or max_chars <= 0:
        return ""
    seen: set[str] = set()
    kept: list[str] = []
    used = 0
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if not line or len(line) < 2 or set(line) <= _SEPARATOR_CHARS:
            continue
        if line in seen:
            continue
        seen.add(line)
        if used + len(line) + 1 > max_chars:
            remaining = max_chars - used - 1
            if remaining >= _MIN_TAIL_CHARS:
                kept.append(line[:remaining])
            break
        kept.append(line)
        used += len(line) + 1
    return "\n".join(kept)


@dataclass(frozen=True)
class ProviderGate:
    """Fail-closed permission check for one provider transmission."""

    enabled: bool
    recheck: Callable[[], bool]
    max_chars: int = MAX_PROVIDER_CHARS

    def permits(self) -> bool:
        if not self.enabled:
            return False
        try:
            return bool(self.recheck())
        except Exception:
            return False
