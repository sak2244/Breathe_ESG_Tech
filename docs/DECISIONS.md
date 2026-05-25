# Engineering Decisions — Breathe ESG Prototype

## SAP: flat CSV export (not IDoc/OData/BAPI)

**Chosen:** CSV upload representing SAP list export (FBL1N-style / custom Z-report).

**Why:** Enterprise ESG onboarding often starts with scheduled CSV drops from SAP teams. No VPN, SAP router, or OAuth setup required for a 4-day prototype.

**Rejected:**
- **IDoc** — needs PI/PO middleware and message-type expertise; overkill for demo.
- **OData** — realistic long-term but requires S/4 connectivity, CSRF, and field catalog discovery.
- **BAPI** — batch jobs on SAP app server; ops-heavy.

**PM questions:** Who owns the export layout per client? How often is the extract refreshed? Are German column headers standard for EU plants?

---

## Utility: Green Button–style portal CSV (not PDF OCR / API)

**Chosen:** CSV with Service, Meter, START/END DATE, USAGE, UNITS (aligned with Oracle Green Button Download My Data).

**Why:** Facilities teams routinely download spreadsheet exports from utility portals. PDF OCR is error-prone and not defensible in a short build.

**Rejected:**
- **PDF bill extraction** — needs OCR, layout templates per utility, human QA.
- **UtilityAPI / Green Button Connect** — correct production path; needs customer consent and API keys.

**PM questions:** Single vs multi-meter accounts? Do we need tariff line items or only kWh totals?

---

## Travel: Concur Expense File Export CSV (not live API)

**Chosen:** Customizable expense line-detail CSV (airfare, hotel, rail, taxi columns).

**Why:** Matches how finance exports to GL when full integration is unavailable (SAP Learning Journey: Expense File Export).

**Rejected:**
- **Concur API** — OAuth, rate limits, travel vs expense product split.
- **Navan API** — same integration cost; sample data harder to source publicly.

**PM questions:** Is distance- or spend-based Scope 3 reporting required for v1? Which emission factor library is authoritative?

---

## Multi-tenancy: shared DB + organization FK

**Why:** Simplest model analysts and engineers can explain in review. Django ORM filters are explicit in viewsets.

**Ignored:** Kubernetes, per-tenant DBs, event sourcing, CQRS.

**PM questions:** Max tenants on shared infra? Any regulatory data residency per org?

---

## Ingestion: synchronous pipeline in HTTP request

**Why:** Sample files &lt; 5MB; avoids Celery/Redis ops for prototype. `IngestionBatch.status` still models async-ready states.

**Breaks at scale:** Request timeouts, memory for large files, no retry on partial failure.

**PM questions:** SLA for 500k-row files? Acceptable partial ingest?

---

## Auth: JWT + active organization on user

**Why:** Stateless API for React SPA; org picker on login when user has multiple memberships.

**Ignored:** SSO/SAML, fine-grained RBAC beyond analyst/admin.

---

## Deployment: Render (default)

**Why:** Managed Postgres + web service + straightforward `render.yaml`. Railway documented as equivalent alternative.

**Env vars:** `DATABASE_URL`, `SECRET_KEY`, `CORS_ALLOWED_ORIGINS`, `DJANGO_SETTINGS_MODULE=config.settings_production`.

---

## Review simulation

**Interviewer:** Why not message queue?  
**Answer:** No client has asked for near-real-time ingest yet; batch CSV is daily/weekly. Queue adds ops burden without demo value.

**Interviewer:** What assumptions are dangerous?  
**Answer:** Single active org per session; travel emissions stub; sync ingest; shared DB without RLS.
