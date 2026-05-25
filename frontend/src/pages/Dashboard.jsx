import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getMe, listBatches } from "../api/client";
import Badge from "../components/Badge";
import HelpBanner from "../components/HelpBanner";
import PageHeader from "../components/PageHeader";
import { sourceLabel } from "../utils/labels";

export default function Dashboard() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [batches, setBatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    Promise.all([getMe(), listBatches()])
      .then(([u, r]) => {
        setUser(u);
        setBatches(r.results || r);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const totals = useMemo(() => {
    return batches.reduce(
      (acc, b) => ({
        rows: acc.rows + (b.row_count || 0),
        suspicious: acc.suspicious + (b.suspicious_count || 0),
        failed: acc.failed + (b.failed_count || 0),
        pending: acc.pending + (b.status === "completed" ? 0 : 1),
      }),
      { rows: 0, suspicious: 0, failed: 0, pending: 0 }
    );
  }, [batches]);

  if (loading) return <div className="layout loading">Loading batches…</div>;

  return (
    <div className="layout">
      <PageHeader
        title="Ingestion batches"
        subtitle={
          user?.active_organization
            ? `Tenant: ${user.active_organization.name}`
            : "Upload and review enterprise source data"
        }
      >
        <Link to="/upload" className="btn btn-primary">
          Upload file
        </Link>
        <Link to="/review?suspicious=true&pending=true" className="btn btn-secondary">
          Review queue
        </Link>
      </PageHeader>

      {error && <div className="alert alert-error">{error}</div>}

      <HelpBanner>
        <strong>Analyst workflow:</strong> Check batches for failed or suspicious rows →
        open <strong>Review</strong> → approve to lock records and preserve audit history.
      </HelpBanner>

      <div className="summary-grid">
        <div className="summary-card">
          <div className="value">{batches.length}</div>
          <div className="label">Batches</div>
        </div>
        <div className="summary-card">
          <div className="value">{totals.rows}</div>
          <div className="label">Total rows</div>
        </div>
        <div className="summary-card accent-suspicious">
          <div className="value">{totals.suspicious}</div>
          <div className="label">Suspicious</div>
        </div>
        <div className="summary-card accent-failed">
          <div className="value">{totals.failed}</div>
          <div className="label">Failed</div>
        </div>
      </div>

      <div className="card">
        {batches.length === 0 ? (
          <div className="empty-state">
            <p>No ingestion batches yet.</p>
            <p>
              <Link to="/upload">Upload a CSV</Link> or run{" "}
              <code>python manage.py seed_demo --ingest-samples</code>
            </p>
          </div>
        ) : (
          <table>
            <thead>
              <tr>
                <th>File</th>
                <th>Source</th>
                <th>Status</th>
                <th>Rows</th>
                <th>Valid</th>
                <th>Suspicious</th>
                <th>Failed</th>
                <th>Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {batches.map((b) => (
                <tr key={b.id} className="row-clickable" onClick={() => navigate(`/batches/${b.id}`)}>
                  <td>
                    <Link to={`/batches/${b.id}`} onClick={(e) => e.stopPropagation()}>
                      {b.file_name}
                    </Link>
                  </td>
                  <td>{sourceLabel(b.source_type)}</td>
                  <td>
                    <Badge type={b.status === "failed" ? "failed-batch" : b.status} />
                  </td>
                  <td>{b.row_count}</td>
                  <td>{b.valid_count}</td>
                  <td>{b.suspicious_count}</td>
                  <td>{b.failed_count}</td>
                  <td>{new Date(b.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
