import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className="w-full border-b border-slate-200 bg-white/80 backdrop-blur sticky top-0 z-30">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <Link to="/" className="text-xl font-bold text-teal-900 tracking-tight">
          MediLens
        </Link>

        <div className="flex flex-wrap items-center gap-3 text-sm">
          {!user && (
            <>
              <Link to="/" className="text-slate-700 hover:text-teal-800 font-medium">
                Home
              </Link>
              <a href="#scan" className="text-slate-700 hover:text-teal-800 font-medium">
                Scan
              </a>
              <Link to="/login" className="text-teal-800 font-medium hover:underline">
                Login
              </Link>
              <Link
                to="/signup"
                className="px-3.5 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white font-medium"
              >
                Sign up
              </Link>
            </>
          )}

          {user?.role === "patient" && (
            <>
              <Link to="/" className="text-slate-700 hover:text-teal-800 font-medium">
                Scan
              </Link>
              <Link to="/medical-file" className="text-slate-700 hover:text-teal-800 font-medium">
                My Medical File
              </Link>
              <Link to="/share" className="text-slate-700 hover:text-teal-800 font-medium">
                Share
              </Link>
              <Link to="/settings" className="text-slate-700 hover:text-teal-800 font-medium">
                Settings
              </Link>
            </>
          )}

          {user?.role === "doctor" && (
            <>
              <Link to="/doctor" className="text-slate-700 hover:text-teal-800 font-medium">
                Dashboard
              </Link>
              <Link to="/messages" className="text-slate-700 hover:text-teal-800 font-medium">
                Messages
              </Link>
              <Link to="/appointments" className="text-slate-700 hover:text-teal-800 font-medium">
                Appointments
              </Link>
            </>
          )}

          {user?.role === "admin" && (
            <Link to="/admin" className="text-slate-700 hover:text-teal-800 font-medium">
              Approvals
            </Link>
          )}

          {user && (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-200">
              <span className="hidden sm:inline text-xs text-slate-600">
                {user.email}
              </span>
              <span className="px-2 py-0.5 rounded-full text-[11px] font-medium bg-teal-50 text-teal-800 border border-teal-200 capitalize">
                {user.role}
              </span>
              <button
                type="button"
                onClick={logout}
                className="px-3 py-1.5 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 cursor-pointer"
              >
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
}
