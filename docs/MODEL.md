# Data Model — Breathe ESG Ingestion Platform

## Purpose

This model separates **immutable source evidence** from **analyst-facing business records**, with tenant isolation and post-approval immutability. It is designed for explainability in review, not generic CRUD.

## Core entities

### Organization (tenant root)

- `Organization`: client boundary (name, slug).
- `User`: Django auth user with `active_organization` for session-scoped tenant context.
- `Membership`: many-to-many user ↔ org with role (`analyst`, `admin`).

**Multi-tenancy strategy:** shared PostgreSQL database, `organization_id` on all tenant-owned tables. Every API queryset filters by `request.user.active_organization`. We intentionally avoided per-tenant schemas or row-level security policies for prototype clarity.

### IngestionBatch

Tracks one upload/API pull attempt:

- `source_type`: `sap_procurement`, `utility_electricity`, `travel_expense`
- `status`: pending → processing → completed/failed
- Aggregate counters: valid, warning, suspicious, failed row counts

Ownership: batch belongs to one organization; `uploaded_by` references the analyst.

### RawRecord (immutable source line)

- `payload_json`: original CSV row as ingested (keys preserved)
- `checksum`: SHA-256 of row content for dedup/debug
- Never updated after creation

### NormalizedRecord (business-facing line)

- One-to-one with `RawRecord`
- Canonical fields: `scope`, `category`, `quantity`, `unit`, dates, facility/vendor/meter codes
- `validation_state`: valid | warning | suspicious | failed
- `review_status`: pending_review | approved | rejected
- `is_locked`: true after approval — service layer blocks further approve/reject and quantity edits
- `approved_by`: FK to user who approved (referential integrity for audit)
- `lineage`: JSON with batch_id, file_name, row_index, source_type

### TransformationLog

- Links raw → normalized
- `rules_applied`: e.g. column_map, unit_normalize, scope_assign
- `transformed_payload`: snapshot of normalized dict at transform time

### AuditEvent (append-only)

- `action`: upload, normalize, flag, edit, approve, reject
- `before_json` / `after_json` for state changes
- `metadata`: batch_id, file_name, flag messages, reject reason

No updates or deletes on audit rows in application code.

## Relationships

```
Organization 1──* IngestionBatch 1──* RawRecord 1──1 NormalizedRecord
                │                              │
                └──* AuditEvent                └──* TransformationLog
```

## Source lineage

Every `NormalizedRecord.lineage` points back to:

1. Source system type (SAP CSV, utility portal CSV, Concur CSV)
2. Ingestion batch and file name
3. Row index in original file

Analysts can open raw JSON alongside normalized fields in the review drawer.

## Normalization strategy

1. **Column mapping** — default SAP/Green Button/Concur header maps; per-org overrides in `ColumnMapping`.
2. **Transform** — source-specific transformer assigns scope/category and parses dates/units.
3. **Unit canonicalization** — e.g. gal → L, MWh → kWh (quantity adjusted).
4. **Suspicion rules** — explicit functions in `services/suspicion.py` (negative fuel, usage spikes, bad airports).

Failed normalization still creates records with `validation_state=failed` so analysts see problematic rows in the queue.

## Scope 1 / 2 / 3 handling

| Source | Default scope | Category examples |
|--------|---------------|-------------------|
| SAP fuel/procurement | Scope 1 | stationary_combustion_fuel |
| Utility electricity | Scope 2 | purchased_electricity |
| Travel (Concur) | Scope 3 | business_travel_air, lodging, rail, ground |

Travel distance/emissions use a **stub** airport-pair lookup (`estimated_distance_km` in metadata). Production would replace this with DEFRA/GHG emission factors — flagged in UI metadata.

## Approval immutability

On `approve`:

- `is_locked = True`, `review_status = approved`, `approved_at` / `approved_by` set
- `AuditEvent` records before/after snapshot
- Re-approval or quantity edit rejected by `reviews.services`

Rejected records remain editable for re-ingestion or manual correction (out of scope for prototype).

## Rationale summary

- **Raw + normalized split** defends audit questions: "show me exactly what the client sent."
- **Batch-level aggregates** give analysts ingestion health without scanning every row.
- **Append-only audit** is practical immutability without event sourcing infrastructure.
