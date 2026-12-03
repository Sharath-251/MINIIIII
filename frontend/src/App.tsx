import { useEffect, useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { motion } from "framer-motion";
import { checkHealth } from "./api/client";
import { Navbar } from "./components/Navbar";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { ReportUploader } from "./components/ReportUploader";
import { AuthProvider } from "./context/AuthContext";
import { usePrefersReducedMotion } from "./hooks/usePrefersReducedMotion";
import { AdminApprovalsPage } from "./pages/AdminApprovalsPage";
import { DoctorDashboardPage } from "./pages/DoctorDashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { MedicalFilePage } from "./pages/MedicalFilePage";
import { SignUpPage } from "./pages/SignUpPage";

function HomePage() {
  const [backendOk, setBackendOk] = useState<boolean | null>(null);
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
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-teal-50 via-slate-50 to-sky-50 text-slate-900">
      <Navbar />

      <main className="flex-1 max-w-4xl w-full mx-auto py-10 px-4 sm:px-6 space-y-12">
        <motion.header
          initial={reducedMotion ? false : { opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="text-center space-y-4"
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
            <div className="rounded-xl bg-red-50 border border-red-200 px-4 py-2.5 text-sm text-red-800 font-medium max-w-lg mx-auto">
              Backend offline: run{" "}
              <code className="font-mono bg-red-100 px-1.5 py-0.5 rounded">npm run dev</code>{" "}
              from the project root.
            </div>
          )}

          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight text-teal-900">
            Understand your lab report in seconds
          </h1>
          <p className="text-lg text-slate-600 max-w-xl mx-auto">
            Upload a photo or PDF of your medical report. Processed in memory only — nothing is saved in guest mode.
          </p>
        </motion.header>

        <section className="grid sm:grid-cols-3 gap-4 text-center">
          {[
            { step: "1. Upload", desc: "Drop a JPG, PNG, or PDF lab report." },
            { step: "2. Extract", desc: "We read values and check normal ranges." },
            { step: "3. Understand", desc: "See clear results or save to your encrypted file." },
          ].map((item) => (
            <div
              key={item.step}
              className="rounded-2xl bg-white/80 p-5 border border-slate-200 shadow-sm"
            >
              <h2 className="font-semibold text-teal-900">{item.step}</h2>
              <p className="text-sm text-slate-600 mt-1">{item.desc}</p>
            </div>
          ))}
        </section>

        <section id="scan">
          <ReportUploader />
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-white/70 py-6 px-4 text-center text-xs text-slate-500">
        This explanation is for understanding only and is not medical advice.
      </footer>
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
                <MedicalFilePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/doctor"
            element={
              <ProtectedRoute>
                <DoctorDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <ProtectedRoute>
                <AdminApprovalsPage />
              </ProtectedRoute>
            }
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
