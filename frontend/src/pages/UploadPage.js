import { useState } from "react";
import { RefreshCw, Upload } from "lucide-react";

import api from "../api";

const COPY = {
  sap: {
    title: "SAP CSV Upload",
    endpoint: "/sap_upload/",
    accept: ".csv",
    mode: "file"
  },
  utility: {
    title: "Utility CSV Upload",
    endpoint: "/utility_upload/",
    accept: ".csv",
    mode: "file"
  },
  travel: {
    title: "Travel Data Fetch",
    endpoint: "/fetch_travel/",
    mode: "fetch"
  }
};

export default function UploadPage({ kind }) {
  const config = COPY[kind];
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage("");
    setError("");
    setLoading(true);

    try {
      const response = config.mode === "fetch" ? await api.get(config.endpoint) : await uploadFile(config.endpoint, file);
      setMessage(`Created ${response.data.created} records.`);
    } catch (err) {
      setError(err.response?.data?.detail || "The ingestion request failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header className="page-header">
        <div>
          <p className="eyebrow">Ingestion</p>
          <h1>{config.title}</h1>
        </div>
      </header>
      <form className="panel upload-form" onSubmit={handleSubmit}>
        {config.mode === "file" && (
          <label>
            Source file
            <input
              aria-label="Source file"
              type="file"
              accept={config.accept}
              onChange={(event) => setFile(event.target.files[0])}
            />
          </label>
        )}
        <button className="primary-button" disabled={loading || (config.mode === "file" && !file)}>
          {config.mode === "fetch" ? <RefreshCw aria-hidden="true" /> : <Upload aria-hidden="true" />}
          {loading ? "Processing" : config.mode === "fetch" ? "Fetch travel data" : "Upload file"}
        </button>
        {message && <div className="success-banner">{message}</div>}
        {error && <div className="error-banner">{error}</div>}
      </form>
    </>
  );
}

export async function uploadFile(endpoint, file) {
  const formData = new FormData();
  formData.append("file", file);
  return api.post(endpoint, formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
}

