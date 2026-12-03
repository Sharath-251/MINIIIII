import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import type { ExtractedItem } from "../api/client";
import { usePrefersReducedMotion } from "../hooks/usePrefersReducedMotion";

function CountUpNumber({ value }: { value: number }) {
  const reducedMotion = usePrefersReducedMotion();
  const [display, setDisplay] = useState(reducedMotion ? value : 0);

  useEffect(() => {
    if (reducedMotion) {
      setDisplay(value);
      return;
    }
    const duration = 600;
    const start = performance.now();
    let raf = 0;

    const tick = (now: number) => {
      const progress = Math.min((now - start) / duration, 1);
      setDisplay(Number((value * progress).toFixed(2)));
      if (progress < 1) {
        raf = requestAnimationFrame(tick);
      } else {
        setDisplay(value);
      }
    };

    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [value, reducedMotion]);

  return <span>{display}</span>;
}

function RangeBar({
  value,
  low,
  high,
  status,
}: {
  value: number;
  low: number | null;
  high: number | null;
  status: ExtractedItem["status"];
}) {
  const reducedMotion = usePrefersReducedMotion();
  if (low === null || high === null || high <= low) {
    return <span className="text-xs text-slate-400">No range</span>;
  }

  const minBound = low - (high - low) * 0.4;
  const maxBound = high + (high - low) * 0.4;
  const clamped = Math.min(Math.max(value, minBound), maxBound);
  const pct = ((clamped - minBound) / (maxBound - minBound)) * 100;

  const dotColor =
    status === "normal"
      ? "bg-emerald-500"
      : status === "borderline"
      ? "bg-amber-500"
      : "bg-rose-500";

  return (
    <div className="w-32 sm:w-40">
      <div className="relative h-2 rounded-full bg-slate-200 overflow-hidden">
        <div
          className="absolute top-0 bottom-0 bg-emerald-200/80"
          style={{
            left: `${((low - minBound) / (maxBound - minBound)) * 100}%`,
            width: `${((high - low) / (maxBound - minBound)) * 100}%`,
          }}
        />
        <motion.div
          initial={reducedMotion ? { left: `${pct}%` } : { left: "0%" }}
          animate={{ left: `${pct}%` }}
          transition={{ duration: 0.6, ease: "easeOut" }}
          className={`absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-3 h-3 rounded-full ring-2 ring-white shadow ${dotColor}`}
        />
      </div>
      <div className="flex justify-between text-[10px] text-slate-400 mt-1">
        <span>{low}</span>
        <span>{high}</span>
      </div>
    </div>
  );
}

const STATUS_BADGE: Record<ExtractedItem["status"], string> = {
  normal: "bg-emerald-50 text-emerald-700 border-emerald-200",
  borderline: "bg-amber-50 text-amber-700 border-amber-200",
  low: "bg-sky-50 text-sky-700 border-sky-200",
  high: "bg-orange-50 text-orange-700 border-orange-200",
  critical: "bg-rose-50 text-rose-700 border-rose-200 font-semibold",
  unknown: "bg-slate-100 text-slate-600 border-slate-200",
};

export function ExtractedTable({ items }: { items: ExtractedItem[] }) {
  if (!items.length) return null;

  return (
    <div className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200 space-y-4">
      <h2 className="text-lg font-semibold text-slate-800">
        Extracted Lab Values
      </h2>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-slate-200 text-slate-500">
              <th className="py-2 pr-4 font-medium">Test</th>
              <th className="py-2 pr-4 font-medium">Value</th>
              <th className="py-2 pr-4 font-medium">Range</th>
              <th className="py-2 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {items.map((item, idx) => (
              <tr key={`${item.name}-${idx}`}>
                <td className="py-3 pr-4 font-medium text-slate-800">
                  {item.name}
                </td>
                <td className="py-3 pr-4 text-slate-900 font-semibold whitespace-nowrap">
                  <CountUpNumber value={item.value} />{" "}
                  <span className="text-xs font-normal text-slate-500">
                    {item.unit || ""}
                  </span>
                </td>
                <td className="py-3 pr-4">
                  <RangeBar
                    value={item.value}
                    low={item.ref_low}
                    high={item.ref_high}
                    status={item.status}
                  />
                </td>
                <td className="py-3">
                  <span
                    className={`inline-block px-2.5 py-0.5 rounded-full text-xs border capitalize ${STATUS_BADGE[item.status]}`}
                  >
                    {item.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
