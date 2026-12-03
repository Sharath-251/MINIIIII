import { useEffect, useState } from "react";
import { API_BASE_URL } from "../api/client";
import { Navbar } from "../components/Navbar";
import { useAuth } from "../context/AuthContext";

interface SavedReport {
  id: number;
  report_date: string | null;
  report_type: string;
  created_at: string;
  extracted_data: Array<{ name: string; value: number; unit?: string; status: string }>;
}

export function MedicalFilePage() {
  const { token } = useAuth();
  const [reports, setReports] = useState<SavedReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!token) return;
    fetch(`${API_BASE_URL}/reports`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error("Could not load reports");
        return res.json();
      })
      .then(setReports)
      .catch((err) => setError(err instanceof Error ? err.message : "Error"))
      .finally(() => setLoading(false));
  }, [token]);

  const handleDelete = async (id: number) => {
    if (!token) return;
    const res = await fetch(`${API_BASE_URL}/reports/${id}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      setReports((prev) => prev.filter((r) => r.id !== id));
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar />
      <main className="max-w-4xl mx-auto p-6 space-y-6">
        <h1 className="text-2xl font-bold text-teal-900">My Medical File</h1>
        {loading && <p className="text-sm text-slate-500">Loading your encrypted reports...</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
        {!loading && !reports.length && (
          <p className="text-sm text-slate-600 bg-white p-6 rounded-2xl border border-slate-200">
            No saved reports yet. Scan a report on the home page to save it here.
          </p>
        )}
        <div className="grid gap-4">
          {reports.map((r) => (
            <div
              key={r.id}
              className="rounded-2xl bg-white p-5 border border-slate-200 shadow-sm flex items-start justify-between gap-4"
            >
              <div>
                <h2 className="font-semibold text-slate-800">{r.report_type}</h2>
                <p className="text-xs text-slate-500">
                  Saved {new Date(r.created_at).toLocaleDateString()} • {r.extracted_data.length} lab items
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleDelete(r.id)}
                className="px-3 py-1.5 rounded-lg text-xs font-medium text-red-700 bg-red-50 hover:bg-red-100 border border-red-200 cursor-pointer"
              >
                Delete
              </button>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
