import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../context/AuthContext";
import { usePrefersReducedMotion } from "../hooks/usePrefersReducedMotion";

export function SaveNudgeCard() {
  const { user } = useAuth();
  const reducedMotion = usePrefersReducedMotion();

  if (user) return null;

  return (
    <motion.div
      initial={reducedMotion ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl bg-teal-50/90 border border-teal-200 p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
    >
      <div>
        <h3 className="font-semibold text-teal-900">
          Save this to your Medical File?
        </h3>
        <p className="text-sm text-teal-800/80">
          Create a free encrypted account to keep your reports and track trends over time.
        </p>
      </div>
      <div className="flex items-center gap-2 shrink-0">
        <Link
          to="/signup"
          className="px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold transition"
        >
          Sign Up
        </Link>
        <Link
          to="/login"
          className="px-4 py-2 rounded-xl bg-white hover:bg-slate-50 text-teal-800 text-sm font-medium border border-teal-200 transition"
        >
          Log In
        </Link>
      </div>
    </motion.div>
  );
}
