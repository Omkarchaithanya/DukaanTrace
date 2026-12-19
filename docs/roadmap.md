# DukaanTrace — Engineering Roadmap (`roadmap.md`)

## Completed (Hackathon Prototype)
- **Phase 0 & 1:** Integer-paise SQLite ledger with `BEFORE UPDATE`/`DELETE` triggers, SHA-256 counterfoil chain, Merkle root, quarantine scanner, and Z3 policy engine (`BSUS-DEMO-2026.2`).
- **Trust & Audit Hardening:** Expiring server-side dossier permits, purpose-specific DPDP consent ledger, `UNSAT` counterexample proof + `unknown` abstention, and non-blocking DB write locks.
- **Multimodal & UX:** Bahi Blue UI, Evidence Action Trace with inline field provenance, From System + From Camera capture, bilingual Web Speech + Sarvam `bulbul:v3` Soundbox TTS, and `390px` Mobile Preview.

## Next (Pre-Pilot)
1. **OS-Isolated Quarantine Worker:** Move `scanner.py` and `pypdf` parsing into a restricted subprocess (`resource` / `seccomp` / non-privileged user) with zero network or DB handles.
2. **Insurer-Reviewed Policy Rules:** Replace synthetic `BSUS-DEMO-2026.2` with a compliance-signed UIN policy table bound to exact PDF page/section hashes.
3. **Trusted Timestamping / Signing:** Add RFC 3161 or HSM-backed signing if legal non-repudiation is required beyond local tamper detection.
4. **30–60 Day Bengaluru Pilot:** Onboard 50 consenting subscription merchants via PIBPL + 50-merchant control group; target `>= 70%` 7-day reviewer-accepted dossier completeness (`< 50%` kill threshold).
