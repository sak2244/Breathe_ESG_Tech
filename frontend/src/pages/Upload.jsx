import { useState } from "react";
import { Link } from "react-router-dom";
import { uploadBatch } from "../api/client";
import PageHeader from "../components/PageHeader";

const SOURCES = [
  {
    value: "sap_procurement",
    label: "SAP Fuel & Procurement",
    hint: "Flat CSV export (WERKS, MENGE, MEINS). Scope 1.",
  },
  {
    value: "utility_electricity",
    label: "Utility Electricity",
    hint: "Green Button–style portal CSV. Scope 2.",
  },
  {
    value: "travel_expense",
    label: "Corporate Travel (Concur)",
    hint: "Expense line export with airports. Scope 3.",
  },
];

export default function Upload() {
  const [sourceType, setSourceType] = useState("sap_procurement");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const selected = SOURCES.find((s) => s.value === sourceType);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!file) {
      setError("Please select a CSV file.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const batch = await uploadBatch(sourceType, file);
      setResult(batch);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="layout">
      <PageHeader
        title="Upload source file"
        subtitle="Ingestion runs synchronously — raw rows are preserved and normalized in one batch."
      />

      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="form-row" style={{ marginBottom: "0.75rem" }}>
            <label>
              <span style={{ display: "block", marginBottom: "0.25rem", fontWeight: 600 }}>
                Source type
              </span>
              <select
                value={sourceType}
                onChange={(e) => setSourceType(e.target.value)}
                style={{ minWidth: "280px" }}
              >
                {SOURCES.map((s) => (
                  <option key={s.value} value={s.value}>
                    {s.label}
                  </option>
                ))}
              </select>
            </label>
          </div>
          {selected && <p className="source-hint">{selected.hint}</p>}

          <div className="form-row">
            <input
              type="file"
              accept=".csv"
              onChange={(e) => {
                setFile(e.target.files[0] || null);
                setError("");
              }}
            />
            <button type="submit" className="btn btn-primary" disabled={loading || !file}>
              {loading ? "Processing…" : "Upload & ingest"}
            </button>
          </div>
        </form>

        {error && <div className="alert alert-error">{error}</div>}

        {result && (
          <div className="upload-result">
            <div className="alert alert-info">
              Batch <strong>#{result.id}</strong> completed — {result.row_count} rows ingested.
            </div>
            <div className="stats">
              <div className="stat">
                <strong>{result.valid_count}</strong>
                valid
              </div>
              <div className="stat">
                <strong>{result.warning_count}</strong>
                warning
              </div>
              <div className="stat">
                <strong>{result.suspicious_count}</strong>
                suspicious
              </div>
              <div className="stat">
                <strong>{result.failed_count}</strong>
                failed
              </div>
            </div>
            <p>
              <Link to={`/batches/${result.id}`} className="btn btn-secondary">
                View batch
              </Link>{" "}
              <Link to={`/review?batch_id=${result.id}&pending=true`}>Review pending rows →</Link>
            </p>
          </div>
        )}
      </div>

      <div className="card card-muted">
        <strong>Sample files</strong>
        <p className="source-hint" style={{ marginBottom: 0 }}>
          Use CSVs from <code>backend/sample_data/</code>: sap_procurement_messy.csv,
          sap_procurement_german_headers.csv, utility_green_button_style.csv,
          concur_travel_export.csv
        </p>
      </div>
    </div>
  );
}
