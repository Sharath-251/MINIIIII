import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { checkHealth } from "./api/client";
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
    <div className="min-h-screen flex flex-col items-center justify-center p-6 bg-slate-50 text-slate-900">
      <h1 className="text-4xl font-bold tracking-tight text-teal-800 mb-3">
        MediLens
      </h1>
      <p className="text-slate-600 mb-6 text-center max-w-md">
        Clear, plain-language explanations for your medical reports.
      </p>

      {backendOk !== null && (
        <motion.div
          initial={reducedMotion ? false : { opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.35 }}
          className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium shadow-sm ${
            backendOk
              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
              : "bg-red-50 text-red-700 border border-red-200"
          }`}
        >
          <span
            className={`w-2.5 h-2.5 rounded-full ${
              backendOk ? "bg-emerald-500" : "bg-red-500"
            }`}
          />
          {backendOk ? "Backend connected" : "Backend offline"}
        </motion.div>
      )}
    </div>
  );
}

export default App;
