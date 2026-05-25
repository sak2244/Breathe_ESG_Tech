# Intentional Omissions — Breathe ESG Prototype

We optimized for **credibility and explainability** under a ~4-day build. These three items are deliberately not implemented.

## 1. PDF utility bill OCR

**Why omitted:** Real facilities workflows prefer portal CSV exports when available. OCR requires per-utility layout templates, confidence scoring, and analyst correction UI — each is a small product on its own.

**What we did instead:** Green Button–style CSV ingest with billing period, meter ID, and kWh normalization.

**Production path:** Partner with UtilityAPI or utility Green Button Connect after customer authorizes meter access.

---

## 2. Live SAP OData / Concur API integration

**Why omitted:** Integration work is dominated by authentication, environment access, field mapping workshops, and error handling — not domain logic. A CSV path proves normalization and review workflows without blocking on client IT timelines.

**What we did instead:** Realistic CSV samples with German/English headers, bad units, and missing fields.

**Production path:** OData for S/4 procurement + Concur Expense File Export or Reporting API with stored refresh tokens.

---

## 3. Asynchronous ingestion workers (Celery/RQ)

**Why omitted:** Prototype files are small; synchronous ingest keeps deployment to a single web process plus Postgres. Batch status enums already model states that workers would update in production.

**What we did instead:** Transactional pipeline in `run_ingestion_pipeline()` with row-level outcomes.

**Production path:** Upload to object storage → queue job → webhook/email on completion; idempotent row keys for retries.

---

## Honorable mentions (also out of scope)

- Re-opening approved records (legal hold / correction workflow)
- Full DEFRA/GHG emission factor engine for travel
- Per-tenant column mapping UI (mappings are seedable via DB/admin only)
