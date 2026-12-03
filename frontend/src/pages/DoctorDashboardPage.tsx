import { useEffect, useState } from "react";
import { API_BASE_URL } from "../api/client";
import { Navbar } from "../components/Navbar";
import { useAuth } from "../context/AuthContext";

interface GrantedPatient {
  patient_id: number;
  email: string;
  report_ids: number[];
}

export function DoctorDashboardPage() {
  const { token } = useAuth();
  const [patients, setPatients] = useState<GrantedPatient[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    fetch(`${API_BASE_URL}/doctor/patients`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (res) => {
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || "Could not load patients");
        }
        return res.json();
      })
      .then(setPatients)
      .catch((err) => setError(err instanceof Error ? err.message : "Error"));
  }, [token]);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar />
      <main className="max-w-4xl mx-auto p-6 space-y-6">
        <h1 className="text-2xl font-bold text-teal-900">Doctor Dashboard</h1>
        {error && (
          <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 text-sm text-amber-800">
            {error}
          </div>
        )}
        {!error && !patients.length && (
          <p className="text-sm text-slate-600 bg-white p-6 rounded-2xl border border-slate-200">
            No patients have granted you report access yet.
          </p>
        )}
        <div className="grid gap-4">
          {patients.map((p) => (
            <div
              key={p.patient_id}
              className="rounded-2xl bg-white p-5 border border-slate-200 shadow-sm"
            >
              <p className="font-semibold text-slate-800">{p.email}</p>
              <p className="text-xs text-slate-500">
                Granted reports: {p.report_ids.join(", ")}
              </p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
