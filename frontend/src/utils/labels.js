export const SOURCE_LABELS = {
  sap_procurement: "SAP Fuel & Procurement",
  utility_electricity: "Utility Electricity",
  travel_expense: "Corporate Travel",
};

export const SCOPE_LABELS = {
  scope1: "Scope 1",
  scope2: "Scope 2",
  scope3: "Scope 3",
};

export const REVIEW_LABELS = {
  pending_review: "Pending",
  approved: "Approved",
  rejected: "Rejected",
};

export function sourceLabel(key) {
  return SOURCE_LABELS[key] || key;
}

export function scopeLabel(key) {
  return SCOPE_LABELS[key] || key;
}

export function reviewBadgeType(status) {
  if (status === "pending_review") return "pending";
  return status;
}
