import { useEffect, useState } from "react";

import api from "../api";

function SummaryTable({ title, labelKey, rows }) {
  return (
    <section className="panel">
      <div className="panel-header">
        <h2>{title}</h2>
      </div>
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Records</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row[labelKey]}>
              <td>{row[labelKey]}</td>
              <td>{row.count}</td>
              <td>{Number(row.total_kg || 0).toLocaleString()}</td>
            </tr>
          ))}
          {rows.length === 0 && (
            <tr>
              <td colSpan="3">No records yet.</td>
            </tr>
          )}
        </tbody>
      </table>
    </section>
  );
}

export default function Dashboard() {
  const [summary, setSummary] = useState({ by_source: [], by_scope: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/emissions/summary/")
      .then((response) => setSummary(response.data))
      .finally(() => setLoading(false));
  }, []);

  const totalRecords = summary.by_source.reduce((sum, row) => sum + row.count, 0);

  return (
    <>
      <header className="page-header">
        <div>
          <p className="eyebrow">Dashboard</p>
          <h1>Emission Review Overview</h1>
        </div>
        <div className="metric">
          <span>{loading ? "--" : totalRecords}</span>
          <small>Total records</small>
        </div>
      </header>
      <div className="summary-grid">
        <SummaryTable title="By Source" labelKey="source_type__name" rows={summary.by_source} />
        <SummaryTable title="By Scope" labelKey="scope_category" rows={summary.by_scope} />
      </div>
    </>
  );
}

