# Breathe ESG — Submission Guide (for reviewers)

## What this is

A **multi-tenant ESG ingestion and analyst review prototype** — not generic CRUD. Enterprise CSVs are preserved as raw evidence, normalized to Scope 1/2/3 activity records, flagged for data quality, reviewed by analysts, and locked after approval with an append-only audit trail.

## 10-minute demo script

1. **Login** with reviewer credentials (shared separately — not in the repository).
2. **Dashboard** — ingestion batches (SAP, utility, travel) with suspicious/failed counts.
3. **Batch detail** — open utility batch; note spike and warning rows.
4. **Review queue** — filter “Suspicious only” + “Pending”; open a row.
5. **Record drawer** — validation flags → **Approve & lock**.
6. **Audit history** — upload → normalize → flag → approve.
7. **Upload** — ingest `sap_procurement_german_headers.csv` (German headers).
8. **Tenant isolation** — second-tenant account shows only that org’s batches.

## Setup (reviewer / local)

See [README.md](../README.md). Requires `SEED_DEMO_PASSWORD` in `backend/.env` before `seed_demo --ingest-samples`.

## Grading rubric alignment

| Criterion | Where to look |
|-----------|----------------|
| **Data model (35%)** | [MODEL.md](MODEL.md), `apps/emissions/models.py` |
| **Defense (25%)** | [DECISIONS.md](DECISIONS.md) |
| **Source realism (20%)** | [SOURCES.md](SOURCES.md), `backend/sample_data/` |
| **Analyst UX (10%)** | Review queue, collapsible source row view |
| **Omissions (10%)** | [TRADEOFFS.md](TRADEOFFS.md) |

## Key engineering claims (say these in review)

- **Why CSV not API?** Client IT timelines; proves normalization + review before integration.
- **Why raw + normalized?** Audit defensibility.
- **Why sync ingest?** Prototype scope; batch status is worker-ready.
- **Travel emissions?** Distance stub — UI warns; not full GHG factors.
- **What breaks at scale?** Large files, utility `"Multiple"` meters, per-client column maps.
