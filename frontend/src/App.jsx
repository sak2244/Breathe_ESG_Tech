import { useEffect, useState } from "react";
import { Navigate, NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { getMe } from "./api/client";
import Dashboard from "./pages/Dashboard";
import Login from "./pages/Login";
import Upload from "./pages/Upload";
import BatchDetail from "./pages/BatchDetail";
import ReviewQueue from "./pages/ReviewQueue";

function RequireAuth({ children }) {
  const token = localStorage.getItem("access_token");
  if (!token) return <Navigate to="/login" replace />;
  return children;
}

function Nav() {
  const navigate = useNavigate();
  const [orgName, setOrgName] = useState("");

  useEffect(() => {
    const cached = localStorage.getItem("user");
    if (cached) {
      try {
        const u = JSON.parse(cached);
        setOrgName(u.active_organization?.name || "");
      } catch {
        /* ignore */
      }
    }
    getMe()
      .then((u) => {
        localStorage.setItem("user", JSON.stringify(u));
        setOrgName(u.active_organization?.name || "");
      })
      .catch(() => {});
  }, []);

  const linkClass = ({ isActive }) => (isActive ? "nav-link active" : "nav-link");

  return (
    <nav className="nav">
      <div className="nav-brand">
        <strong>Breathe ESG</strong>
        {orgName && <span className="nav-org">{orgName}</span>}
      </div>
      <NavLink to="/" end className={linkClass}>
        Batches
      </NavLink>
      <NavLink to="/upload" className={linkClass}>
        Upload
      </NavLink>
      <NavLink to="/review" className={linkClass}>
        Review
      </NavLink>
      <span className="spacer" />
      <button
        type="button"
        className="btn btn-secondary"
        onClick={() => {
          localStorage.clear();
          navigate("/login");
        }}
      >
        Logout
      </button>
    </nav>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/*"
        element={
          <RequireAuth>
            <Nav />
            <main className="app-main">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/upload" element={<Upload />} />
                <Route path="/batches/:id" element={<BatchDetail />} />
                <Route path="/review" element={<ReviewQueue />} />
              </Routes>
            </main>
          </RequireAuth>
        }
      />
    </Routes>
  );
}
