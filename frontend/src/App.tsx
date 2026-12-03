import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { checkHealth } from "./api/client";
import { ReportUploader } from "./components/ReportUploader";
import { usePrefersReducedMotion } from "./hooks/usePrefersReducedMotion";

export function App() {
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
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-slate-50 to-sky-50 text-slate-900 py-12 px-4 sm:px-6">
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

export default App;
