import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { listRecords } from "../api/client";
import Badge from "../components/Badge";
import HelpBanner from "../components/HelpBanner";
import PageHeader from "../components/PageHeader";
import RecordDrawer from "../components/RecordDrawer";
import { sourceLabel } from "../utils/labels";

export default function ReviewQueue() {
  const [searchParams] = useSearchParams();
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    suspicious: searchParams.get("suspicious") === "true",
    pending: searchParams.get("pending") !== "false",
    batch_id: searchParams.get("batch_id") || "",
    validation_state: searchParams.get("validation_state") || "",
  });
  const [selectedId, setSelectedId] = useState(
    searchParams.get("highlight") ? Number(searchParams.get("highlight")) : null
  );

  function load() {
    setLoading(true);
    const q = new URLSearchParams();
    if (filters.suspicious) q.set("suspicious", "true");
    if (filters.pending) q.set("pending", "true");
    if (filters.batch_id) q.set("batch_id", filters.batch_id);
    if (filters.validation_state) q.set("validation_state", filters.validation_state);
    listRecords(q.toString())
      .then((r) => setRecords(r.results || r))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, [filters]);

  useEffect(() => {
    const highlight = searchParams.get("highlight");
    if (highlight) setSelectedId(Number(highlight));
  }, [searchParams]);

  function updateFilter(key, value) {
    setFilters((f) => ({ ...f, [key]: value }));
  }

  return (
    <div className="layout">
      <PageHeader
        title="Review queue"
        subtitle="Approve or reject normalized records. Approved rows are locked."
      />

      <HelpBanner>
        Click a row to review. Yellow/orange badges need attention.{" "}
        <strong>Approve & lock</strong> when data is correct — it cannot be edited after.
      </HelpBanner>

      <div className="filters">
        <label>
          <input
            type="checkbox"
            checked={filters.pending}
            onChange={(e) => updateFilter("pending", e.target.checked)}
          />
          Pending only
        </label>
        <label>
          <input
            type="checkbox"
            checked={filters.suspicious}
            onChange={(e) => updateFilter("suspicious", e.target.checked)}
          />
          Suspicious only
        </label>
        <input
          placeholder="Batch ID"
          value={filters.batch_id}
          onChange={(e) => updateFilter("batch_id", e.target.value)}
          style={{ width: "100px" }}
        />
        <select
          value={filters.validation_state}
          onChange={(e) => updateFilter("validation_state", e.target.value)}
        >
          <option value="">All validation</option>
          <option value="valid">Valid</option>
          <option value="warning">Warning</option>
          <option value="suspicious">Suspicious</option>
          <option value="failed">Failed</option>
        </select>
        {!loading && (
          <span className="record-count">{records.length} records</span>
        )}
      </div>

      <div className="card">
        {loading ? (
          <div className="loading">Loading records…</div>
        ) : records.length === 0 ? (
          <div className="empty-state">
            <p>No records match these filters.</p>
            <Link to="/">View batches</Link>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Source</th>
                <th>Scope</th>
                <th>Category</th>
                <th>Validation</th>
                <th>Review</th>
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr
                  key={r.id}
                  className="row-clickable"
                  onClick={() => setSelectedId(r.id)}
                >
                  <td>{r.id}</td>
                  <td>{sourceLabel(r.source_type)}</td>
                  <td>{r.scope}</td>
                  <td>{r.category}</td>
                  <td>
                    <Badge type={r.validation_state} />
                  </td>
                  <td>
                    <Badge type={r.review_status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <RecordDrawer
        recordId={selectedId}
        onClose={() => setSelectedId(null)}
        onUpdated={load}
      />
    </div>
  );
}
