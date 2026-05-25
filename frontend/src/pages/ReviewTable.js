import { useEffect, useState } from "react";
import { Check } from "lucide-react";

import api from "../api";

export default function ReviewTable() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/emissions/?approved=false")
      .then((response) => setRecords(response.data))
      .finally(() => setLoading(false));
  }, []);

  async function approveRecord(recordId) {
    await api.patch(`/emissions/${recordId}/`, { approved: true });
    setRecords((current) => current.filter((record) => record.id !== recordId));
  }

  return (
    <>
      <header className="page-header">
        <div>
          <p className="eyebrow">Review</p>
          <h1>Pending Emission Records</h1>
        </div>
        <div className="metric">
          <span>{loading ? "--" : records.length}</span>
          <small>Pending</small>
        </div>
      </header>
      <section className="panel">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Source</th>
              <th>Scope</th>
              <th>Amount</th>
              <th>Units</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.id}>
                <td>{new Date(record.timestamp).toLocaleDateString()}</td>
                <td>{record.source_type_name}</td>
                <td>{record.scope_category}</td>
                <td>{Number(record.normalized_amount).toLocaleString()}</td>
                <td>{record.normalized_units}</td>
                <td>
                  <button className="icon-button" aria-label={`Approve record ${record.id}`} onClick={() => approveRecord(record.id)}>
                    <Check aria-hidden="true" />
                  </button>
                </td>
              </tr>
            ))}
            {!loading && records.length === 0 && (
              <tr>
                <td colSpan="6">No pending records.</td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </>
  );
}

