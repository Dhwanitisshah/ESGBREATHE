import { BarChart3, FileUp, Gauge, LogOut, Plane, Table2 } from "lucide-react";
import { Link, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "./state/AuthContext";
import Dashboard from "./pages/Dashboard";
import LoginPage from "./pages/LoginPage";
import ReviewTable from "./pages/ReviewTable";
import UploadPage from "./pages/UploadPage";

function ProtectedRoute({ children }) {
  const auth = useAuth();
  const location = useLocation();

  if (!auth.isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return children;
}

function Shell({ children }) {
  const auth = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await auth.logout();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <Gauge aria-hidden="true" />
          <span>ESGBreathe</span>
        </div>
        <nav className="nav-links" aria-label="Primary">
          <Link to="/"><BarChart3 aria-hidden="true" />Dashboard</Link>
          <Link to="/sap-upload"><FileUp aria-hidden="true" />SAP Upload</Link>
          <Link to="/utility-upload"><FileUp aria-hidden="true" />Utility Upload</Link>
          <Link to="/travel"><Plane aria-hidden="true" />Travel Fetch</Link>
          <Link to="/review"><Table2 aria-hidden="true" />Review</Link>
        </nav>
        <div className="tenant-chip">{auth.user?.tenant_name || "Tenant"}</div>
        <button className="ghost-button" onClick={handleLogout}>
          <LogOut aria-hidden="true" />
          Logout
        </button>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}

function ProtectedShell({ children }) {
  return (
    <ProtectedRoute>
      <Shell>{children}</Shell>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<ProtectedShell><Dashboard /></ProtectedShell>} />
      <Route path="/sap-upload" element={<ProtectedShell><UploadPage kind="sap" /></ProtectedShell>} />
      <Route path="/utility-upload" element={<ProtectedShell><UploadPage kind="utility" /></ProtectedShell>} />
      <Route path="/travel" element={<ProtectedShell><UploadPage kind="travel" /></ProtectedShell>} />
      <Route path="/review" element={<ProtectedShell><ReviewTable /></ProtectedShell>} />
    </Routes>
  );
}

