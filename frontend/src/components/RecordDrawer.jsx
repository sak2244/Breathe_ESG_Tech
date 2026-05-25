import { useEffect, useState } from "react";
import Badge from "./Badge";
import {
  approveRecord,
  getRecord,
  listAudit,
  rejectRecord,
} from "../api/client";
import Collapsible from "./Collapsible";
import SourceRowTable from "./SourceRowTable";
import { scopeLabel, sourceLabel } from "../utils/labels";
import { SCOPE_HELP } from "../utils/scopeHelp";

export default function RecordDrawer({ recordId, onClose, onUpdated }) {
  const [record, setRecord] = useState(null);
  const [audit, setAudit] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionLoading, setActionLoading] = useState(false);
  const [rejectReason, setRejectReason] = useState("");

  useEffect(() => {
    if (!recordId) return;
    setLoading(true);
    setError("");
    Promise.all([
      getRecord(recordId),
      listAudit(`entity_type=normalized_record&entity_id=${recordId}`),
    ])
      .then(([rec, auditRes]) => {
        setRecord(rec);
        setAudit(auditRes.results || auditRes);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [recordId]);

  async function handleApprove() {
    setActionLoading(true);
    setError("");
    try {
      await approveRecord(recordId);
      onUpdated?.();
      onClose();
    } catch (e) {
      setError(e.message);
    } finally {
      setActionLoading(false);
    }
  }

  async function handleReject() {
    setActionLoading(true);
    setError("");
    try {
      await rejectRecord(recordId, rejectReason);
      onUpdated?.();
      onClose();
    } catch (e) {
      setError(e.message);
    } finally {
      setActionLoading(false);
    }
  }

  if (!recordId) return null;

  const canReview =
    record &&
    !record.is_locked &&
    record.review_status === "pending_review";

  return (
    <div className="drawer-overlay" onClick={onClose}>
      <div className="drawer" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header">
          <div>
            <strong>Record #{recordId}</strong>
            {record && (
              <div style={{ marginTop: "0.35rem" }}>
                <Badge type={record.validation_state} />{" "}
                <Badge type={record.review_status} />
                {record.is_locked && (
                  <span className="badge badge-approved" style={{ marginLeft: "0.25rem" }}>
                    Locked
                  </span>
                )}
              </div>
            )}
          </div>
          <button type="button" className="btn btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>

        <div className="drawer-body">
          {loading && <p className="loading">Loading…</p>}
          {error && <div className="alert alert-error">{error}</div>}

          {record && (
            <>
              <div className="drawer-section">
                <h3>Normalized data</h3>
                <dl className="detail-grid">
                  <dt>Source</dt>
                  <dd>{sourceLabel(record.source_type)}</dd>
                  <dt>Scope</dt>
                  <dd title={SCOPE_HELP[record.scope]}>
                    {scopeLabel(record.scope)}
                  </dd>
                  <dt>Category</dt>
                  <dd>{record.category}</dd>
                  <dt>Quantity</dt>
                  <dd>
                    {record.quantity != null
                      ? `${record.quantity} ${record.unit}`
                      : "—"}
                  </dd>
                  <dt>Activity date</dt>
                  <dd>
                    {record.activity_date ||
                      (record.period_start && record.period_end
                        ? `${record.period_start} → ${record.period_end}`
                        : "—")}
                  </dd>
                  {record.facility_code && (
                    <>
                      <dt>Facility</dt>
                      <dd>{record.facility_code}</dd>
                    </>
                  )}
                  {record.meter_id && (
                    <>
                      <dt>Meter</dt>
                      <dd>{record.meter_id}</dd>
                    </>
                  )}
                </dl>
              </div>

              {record.validation_messages?.length > 0 && (
                <div className="alert alert-warn">
                  <strong>Validation flags</strong>
                  <ul style={{ margin: "0.5rem 0 0", paddingLeft: "1.25rem" }}>
                    {record.validation_messages.map((m, i) => (
                      <li key={i}>{m}</li>
                    ))}
                  </ul>
                </div>
              )}

              {record.metadata_json?.distance_is_stub && (
                <div className="alert alert-info">
                  Travel distance is a prototype stub (airport lookup), not GHG
                  emission factors.
                </div>
              )}

              {canReview && (
                <div className="drawer-actions">
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={handleApprove}
                    disabled={actionLoading}
                  >
                    Approve & lock
                  </button>
                  <input
                    placeholder="Reject reason (optional)"
                    value={rejectReason}
                    onChange={(e) => setRejectReason(e.target.value)}
                  />
                  <button
                    type="button"
                    className="btn btn-danger"
                    onClick={handleReject}
                    disabled={actionLoading}
                  >
                    Reject
                  </button>
                </div>
              )}

              <div className="drawer-section">
                <Collapsible
                  title="Original file row"
                  hint="as uploaded by client"
                >
                  <SourceRowTable
                    payload={record.raw_record?.payload_json}
                  />
                </Collapsible>
                <Collapsible title="Technical JSON" hint="for engineers">
                  <pre className="json">
                    {JSON.stringify(record.raw_record?.payload_json, null, 2)}
                  </pre>
                </Collapsible>
              </div>

              {record.metadata_json?.estimated_distance_km != null && (
                <div className="drawer-section">
                  <h3>Travel estimate</h3>
                  <p>
                    Estimated distance:{" "}
                    <strong>{record.metadata_json.estimated_distance_km} km</strong>
                    {record.metadata_json.from_airport &&
                      record.metadata_json.to_airport && (
                        <>
                          {" "}
                          ({record.metadata_json.from_airport} →{" "}
                          {record.metadata_json.to_airport})
                        </>
                      )}
                  </p>
                </div>
              )}

              {record.metadata_json &&
                Object.keys(record.metadata_json).length > 0 && (
                  <Collapsible title="Full metadata" hint="optional">
                    <pre className="json">
                      {JSON.stringify(record.metadata_json, null, 2)}
                    </pre>
                  </Collapsible>
                )}

              <div className="drawer-section">
                <h3>Audit history</h3>
                {audit.length === 0 ? (
                  <p className="source-hint">No audit events yet.</p>
                ) : (
                  <ul className="timeline">
                    {audit.map((e) => (
                      <li key={e.id}>
                        <div className="time">
                          {new Date(e.created_at).toLocaleString()}
                        </div>
                        <strong>{e.action}</strong> — {e.actor_name || "system"}
                        {e.metadata?.reason && (
                          <div>Reason: {e.metadata.reason}</div>
                        )}
                        {e.metadata?.messages && (
                          <div>{JSON.stringify(e.metadata.messages)}</div>
                        )}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
