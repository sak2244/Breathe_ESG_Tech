import { REVIEW_LABELS } from "../utils/labels";

const VALIDATION_LABELS = {
  valid: "Valid",
  warning: "Warning",
  suspicious: "Suspicious",
  failed: "Failed",
};

export default function Badge({ type, children }) {
  const label =
    children ||
    REVIEW_LABELS[type] ||
    VALIDATION_LABELS[type] ||
    (type || "").replace(/_/g, " ");
  const variant = type === "pending_review" ? "pending" : type || "pending";
  return <span className={`badge badge-${variant}`}>{label}</span>;
}
