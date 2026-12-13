# Workspace integration audit

| Workspace | Existing integration | Gaps found before implementation |
| --- | --- | --- |
| App shell and Judge Controls | React tab state, merchant/ledger reads, consent mutations, audit trace and demo controls | Trust inspector hidden on mobile. Reset and tamper operate on the active database. |
| Bahi | Ledger totals, coverage comparison, pending candidates, sandbox queue, Soundbox | Audio control only toggles animation. Financial formatting uses floating-point division. |
| Intake | Upload scanner, offline fixture extractor, voice parser, candidate confirmation, settlement webhook | Upload retries create extra drafts. File contents and the exact candidate-to-entry link are discarded. Activity can describe an unrelated request. |
| Counterfoil | Ledger list, SHA-256 verification, Merkle head, QR route, ReportLab export | Missing original-versus-confirmed values, historical status, document preview, selected dossier and full lineage. |
| Policy Z3 | Typed request to FastAPI, integer Z3 model, citations and abstention | An earlier failed request can leave an old result visible. Validate the actual service using synthetic inputs. |
| Replay | Two scenarios, five stages, policy evaluation and mock PIBPL queue | Export endpoints accept a request without approval. Checkbox can carry over to changed facts. |
| Data boundary | SQLite append-only triggers, server-selected demo merchant, quarantine without DB handles, deterministic approval digest | Private workspace assumes local access. A verification link must disclose only scoped status. |

The implementation retains React, TypeScript, Vite, FastAPI, SQLite, Z3, ReportLab and the existing hash algorithms. Historical seed and manual records have no retained source document. Source previews and field comparisons must identify those gaps.

## Running the verification portal

A build of the React app serves the QR page through FastAPI as well as Vite. For a phone demonstration, set `BAHI_VERIFICATION_ORIGIN` to a verification origin reachable by the phone before starting FastAPI. Localhost QR links resolve on the device that opens them. Private merchant operations are scoped to the loopback desktop. Only the QR verification route needs to be exposed.

Judge reset opens fresh synthetic data. Tamper forks the active SQLite workspace and verifies the modified copy. **Return to merchant ledger** restores the previous workspace. Disposable workspace QR links expire when that backend process exits.

New uploads retain their original bytes, digest and confirmation link. Selected dossier JSON includes original files as base64. The PDF dossier includes them as attachments. Older seed or manual records display the lineage available in SQLite.

## Regression checks

Run the repository backend tests and adversarial evaluations, then the frontend production build. `node frontend/tests/workspaces.mjs` exercises the browser workflow against an isolated temporary backend. It uses an installed Playwright package and Chromium. Override their locations with `BAHI_PLAYWRIGHT` and `BAHI_CHROMIUM` when using an existing local installation. The script writes the screenshots into `docs/screenshots`.

## Visual comparison

The reference uses a desktop navigation rail, a blue-and-white merchant summary, three intake columns, a three-panel vault and a five-step rehearsal. The screenshots in `docs/screenshots` show these layouts against a synthetic merchant ledger. The dashboard places the storefront beside the merchant identity, uses separate stock and cover bars, and keeps the technical inspector collapsed. The passport adds its verification QR and document lineage inside the vault. The proof lab screenshot shows the actual successful solver response for the captured scenario.

All five workspaces were exercised at 1920, 1440, 1280, 1024, 768 and 390 pixels. Browser checks cover horizontal overflow, source preview, explicit confirmation, replayed settlement receipts, independent QR navigation, isolated tampering, selected dossier export and verification-service failure.
