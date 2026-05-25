# Source Research Notes — Sample Data Realism

## A. SAP Fuel & Procurement

### Real-world format researched

- SAP Community / Spiceworks: vendor line items exported via **FBL1N** → List → Export → Spreadsheet/CSV.
- Custom Z-program uploads use CSV with plant (`WERKS`), vendor (`LIFNR`), material (`MATNR`), quantity (`MENGE`), unit (`MEINS`), posting date (`BUDAT`).

### What we learned

- Dates appear as ISO, `DD.MM.YYYY`, or `YYYYMMDD` in the same file.
- Units vary (`L`, `GAL`, `KG`) and sometimes missing.
- German header aliases appear when export locale is DE.

### Why sample data looks realistic

[`backend/sample_data/sap_procurement_messy.csv`](../backend/sample_data/sap_procurement_messy.csv) includes negative quantity, empty unit, invalid plant `9999`, and mixed date formats.

[`backend/sample_data/sap_procurement_german_headers.csv`](../backend/sample_data/sap_procurement_german_headers.csv) uses German headers (`Werk`, `Lieferant`, `Menge`, `Einheit`, `Budat`) to prove the column-mapping layer.

### What breaks in production

- Client-specific column renames not in default mapping table.
- Multi-company code (`BUKRS`) not modeled — all rows assumed one org tenant.
- Currency amounts vs physical quantities conflated in some SAP views.

---

## B. Utility Electricity

### Real-world format researched

- Oracle **Green Button Download My Data**: CSV columns Service, Meter, TYPE, START DATE, END DATE, USAGE, UNITS (kWh).
- BGE CDWeb guidelines: non-calendar billing cycles, interval vs monthly exports, `"Multiple"` when several meters exist.

### What we learned

- Billing periods often do not align to calendar months.
- Spike months and overlapping periods happen with estimated reads or meter changes.
- `MWh` occasionally appears instead of `kWh`.

### Why sample data looks realistic

[`backend/sample_data/utility_green_button_style.csv`](../backend/sample_data/utility_green_button_style.csv) has a 4× usage spike row, overlapping periods on `MTR-002`, `Multiple` meter, and one `MWh` row.

### What breaks in production

- Many meters hidden behind `"Multiple"` — requires account-level drill-down.
- Tariff riders and demand charges not in simple USAGE column.
- Timezone boundaries for interval data.

---

## C. Corporate Travel (SAP Concur)

### Real-world format researched

- SAP Learning Journey: **Expense File Export** — customizable CSV line details (expense type, dates, amounts).
- Community posts note exports are often report-level, not line-level, unless Cognos/warehouse is used — we assume finance configured line extract.

### What we learned

- Flights use airport codes, not distances; emissions rarely in export.
- Hotels use city + nights; ground/rail miscoded as taxi.
- Same origin/destination possible from data entry errors.

### Why sample data looks realistic

[`backend/sample_data/concur_travel_export.csv`](../backend/sample_data/concur_travel_export.csv) includes `LAX-LAX`, unknown `XXX-YYY` airports, missing amount, and rail vs taxi ambiguity.

### What breaks in production

- Expense type strings differ per company policy.
- Multi-leg trips collapsed to one line.
- [`airport_distances.json`](../backend/sample_data/airport_distances.json) is a stub — production needs factor library + great-circle or vendor distance API.
