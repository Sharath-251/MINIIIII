import { useEffect, useState } from "react";
import { API_BASE_URL } from "../api/client";
import { Navbar } from "../components/Navbar";
import { useAuth } from "../context/AuthContext";

interface PendingDoctor {
  user_id: number;
  email: string;
  registration_number: string;
  specialization: string;
  hospital: string;
}

export function AdminApprovalsPage() {
  const { token } = useAuth();
  const [doctors, setDoctors] = useState<PendingDoctor[]>([]);

  useEffect(() => {
    if (!token) return;
    fetch(`${API_BASE_URL}/admin/doctors/pending`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => (res.ok ? res.json() : []))
      .then(setDoctors);
  }, [token]);

  const handleAction = async (userId: number, action: "approve" | "reject") => {
    if (!token) return;
    const res = await fetch(`${API_BASE_URL}/admin/doctors/${userId}/${action}`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
    if (res.ok) {
      setDoctors((prev) => prev.filter((d) => d.user_id !== userId));
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar />
      <main className="max-w-4xl mx-auto p-6 space-y-6">
        <h1 className="text-2xl font-bold text-teal-900">Pending Doctor Approvals</h1>
        {!doctors.length && (
          <p className="text-sm text-slate-600 bg-white p-6 rounded-2xl border border-slate-200">
            No pending doctor applications.
          </p>
        )}
        <div className="grid gap-4">
          {doctors.map((d) => (
            <div
              key={d.user_id}
              className="rounded-2xl bg-white p-5 border border-slate-200 shadow-sm flex items-center justify-between gap-4"
            >
              <div>
                <p className="font-semibold text-slate-800">{d.email}</p>
                <p className="text-xs text-slate-500">
                  {d.specialization} • {d.hospital} • Reg: {d.registration_number}
                </p>
              </div>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => handleAction(d.user_id, "approve")}
                  className="px-3 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-medium cursor-pointer"
                >
                  Approve
                </button>
                <button
                  type="button"
                  onClick={() => handleAction(d.user_id, "reject")}
                  className="px-3 py-1.5 rounded-lg bg-red-50 hover:bg-red-100 text-red-700 border border-red-200 text-xs font-medium cursor-pointer"
                >
                  Reject
                </button>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
