import { useEffect, useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { motion } from "framer-motion";
import { checkHealth } from "./api/client";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { ReportUploader } from "./components/ReportUploader";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { usePrefersReducedMotion } from "./hooks/usePrefersReducedMotion";
import { LoginPage } from "./pages/LoginPage";
import { SignUpPage } from "./pages/SignUpPage";

function HomePage() {
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
  const { user, logout } = useAuth();
  const reducedMotion = usePrefersReducedMotion();

  useEffect(() => {
    let active = true;
    checkHealth().then((ok) => {
      if (active) setBackendOk(ok);
    });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-slate-50 to-sky-50 text-slate-900 py-8 px-4 sm:px-6">
      <nav className="max-w-4xl mx-auto flex items-center justify-between mb-8">
        <Link to="/" className="text-xl font-bold text-teal-900">
          MediLens
        </Link>
        <div className="flex items-center gap-3 text-sm">
          {user ? (
            <>
              <span className="text-slate-600 hidden sm:inline">{user.email}</span>
              <button
                type="button"
                onClick={logout}
                className="px-3.5 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 cursor-pointer"
              >
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-teal-800 font-medium hover:underline">
                Log in
              </Link>
              <Link
                to="/signup"
                className="px-3.5 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white font-medium"
              >
                Sign up
              </Link>
            </>
          )}
        </div>
      </nav>

      <div className="max-w-3xl mx-auto space-y-8">
        <motion.header
          initial={reducedMotion ? false : { opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="text-center space-y-3"
        >
          <div className="flex justify-center">
            {backendOk !== null && (
              <span
                className={`inline-flex items-center gap-2 px-3.5 py-1 rounded-full text-xs font-medium ${
                  backendOk
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : "bg-red-50 text-red-700 border border-red-200"
                }`}
              >
                <span
                  className={`w-2 h-2 rounded-full ${
                    backendOk ? "bg-emerald-500" : "bg-red-500"
                  }`}
                />
                {backendOk ? "Backend connected" : "Backend offline"}
              </span>
            )}
          </div>
          {backendOk === false && (
            <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-2.5 text-sm text-red-800 font-medium">
              Backend offline: run <code className="font-mono bg-red-100 px-1.5 py-0.5 rounded">npm run dev</code> from the project root.
            </div>
          )}
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-teal-900">
            MediLens
          </h1>
          <p className="text-lg text-slate-600 max-w-xl mx-auto">
            Upload your lab report to see what your numbers mean in clear, everyday language.
          </p>
        </motion.header>

        <ReportUploader />
      </div>
    </div>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignUpPage />} />
          <Route
            path="/medical-file"
            element={
              <ProtectedRoute>
                <div className="p-8 text-center">Medical File (Encrypted)</div>
              </ProtectedRoute>
            }
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
