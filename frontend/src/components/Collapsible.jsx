import { useState } from "react";

export default function Collapsible({ title, hint, defaultOpen = false, children }) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className="collapsible">
      <button
        type="button"
        className="collapsible-trigger"
        onClick={() => setOpen(!open)}
        aria-expanded={open}
      >
        <span>{open ? "▼" : "▶"}</span>
        <span>{title}</span>
        {hint && <span className="collapsible-hint">{hint}</span>}
      </button>
      {open && <div className="collapsible-content">{children}</div>}
    </div>
  );
}
