import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getBatch, listRecords } from "../api/client";
import Badge from "../components/Badge";
import PageHeader from "../components/PageHeader";
import RecordDrawer from "../components/RecordDrawer";
import { sourceLabel } from "../utils/labels";

export default function BatchDetail() {
  const { id } = useParams();
  const [batch, setBatch] = useState(null);
  const [records, setRecords] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);

  function load() {
    setLoading(true);
    Promise.all([getBatch(id), listRecords(`batch_id=${id}`)])
      .then(([b, r]) => {
        setBatch(b);
        setRecords(r.results || r);
      })
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, [id]);

  if (loading) return <div className="layout loading">Loading batch…</div>;
  if (!batch) return <div className="layout">Batch not found.</div>;

  return (
    <div className="layout">
      <p className="breadcrumb">
        <Link to="/">Batches</Link> / {batch.file_name}
      </p>

      <PageHeader title={batch.file_name} subtitle={sourceLabel(batch.source_type)}>
        <Badge type={batch.status === "failed" ? "failed-batch" : batch.status} />
        <Link to={`/review?batch_id=${id}&pending=true`} className="btn btn-primary">
          Review batch
        </Link>
      </PageHeader>

      <div className="summary-grid">
        <div className="summary-card">
          <div className="value">{batch.row_count}</div>
          <div className="label">Rows</div>
        </div>
        <div className="summary-card accent-valid">
          <div className="value">{batch.valid_count}</div>
          <div className="label">Valid</div>
        </div>
        <div className="summary-card">
          <div className="value">{batch.warning_count}</div>
          <div className="label">Warning</div>
        </div>
        <div className="summary-card accent-suspicious">
          <div className="value">{batch.suspicious_count}</div>
          <div className="label">Suspicious</div>
        </div>
        <div className="summary-card accent-failed">
          <div className="value">{batch.failed_count}</div>
          <div className="label">Failed</div>
        </div>
      </div>

      {batch.error_summary && (
        <div className="alert alert-error">{batch.error_summary}</div>
      )}

      <div className="card">
        <p className="record-count">{records.length} normalized records</p>
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Scope</th>
              <th>Category</th>
              <th>Quantity</th>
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
                <td>{r.scope}</td>
                <td>{r.category}</td>
                <td>
                  {r.quantity != null ? `${r.quantity} ${r.unit}` : "—"}
                </td>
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
        {records.length === 0 && (
          <div className="empty-state">No records in this batch.</div>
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
