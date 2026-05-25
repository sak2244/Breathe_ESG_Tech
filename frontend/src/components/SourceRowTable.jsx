/** Human-readable view of original CSV row for analysts */
export default function SourceRowTable({ payload }) {
  if (!payload || typeof payload !== "object") {
    return <p className="source-hint">No source data.</p>;
  }

  const entries = Object.entries(payload);

  return (
    <table className="source-table">
      <tbody>
        {entries.map(([key, value]) => (
          <tr key={key}>
            <th>{key}</th>
            <td>{value === "" || value == null ? "—" : String(value)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
