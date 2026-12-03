import { useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { uploadReport, type UploadResponse } from "../api/client";
import { ExtractedTable } from "./ExtractedTable";
import { SaveNudgeCard } from "./SaveNudgeCard";
import { usePrefersReducedMotion } from "../hooks/usePrefersReducedMotion";

const STEPS = [
  "Reading file in memory...",
  "Enhancing image clarity...",
  "Running OCR text extraction...",
];

export function ReportUploader() {
  const reducedMotion = usePrefersReducedMotion();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [result, setResult] = useState<UploadResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSelectFile = (selected: File | null) => {
    if (!selected) return;
    setFile(selected);
    setResult(null);
    setError(null);
    if (selected.type.startsWith("image/")) {
      const url = URL.createObjectURL(selected);
      setPreviewUrl(url);
    } else {
      setPreviewUrl(null);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) handleSelectFile(dropped);
  };

  const handleScan = async () => {
    if (!file) return;
    setIsScanning(true);
    setError(null);
    setResult(null);
    setStepIndex(0);

    const timer = window.setInterval(() => {
      setStepIndex((prev) => (prev < STEPS.length - 1 ? prev + 1 : prev));
    }, 900);

    try {
      const data = await uploadReport(file);
      setResult(data);
      if (data.extracted_items?.length) {
        sessionStorage.setItem("pending_scan", JSON.stringify(data.extracted_items));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not scan report.");
    } finally {
      window.clearInterval(timer);
      setIsScanning(false);
    }
  };

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      {/* Drag & Drop Zone */}
      <motion.div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        animate={
          reducedMotion
            ? undefined
            : { scale: isDragging ? 1.02 : 1 }
        }
        className={`relative rounded-2xl border-2 border-dashed p-8 text-center transition-colors bg-white/90 backdrop-blur shadow-sm ${
          isDragging
            ? "border-teal-500 bg-teal-50/70"
            : "border-slate-300 hover:border-teal-400"
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.pdf,image/jpeg,image/png,application/pdf"
          className="hidden"
          onChange={(e) => handleSelectFile(e.target.files?.[0] || null)}
        />
        <input
          ref={cameraInputRef}
          type="file"
          accept="image/*"
          capture="environment"
          className="hidden"
          onChange={(e) => handleSelectFile(e.target.files?.[0] || null)}
        />

        <p className="text-lg font-medium text-slate-800 mb-2">
          Drop your medical report here
        </p>
        <p className="text-sm text-slate-500 mb-6">
          Supports JPG, PNG, or PDF. Processed in memory only — nothing is saved.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-3">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="px-6 py-3 rounded-xl bg-teal-600 hover:bg-teal-700 text-white font-semibold shadow-sm transition cursor-pointer"
          >
            Choose File
          </button>
          <button
            type="button"
            onClick={() => cameraInputRef.current?.click()}
            className="px-5 py-3 rounded-xl bg-sky-50 hover:bg-sky-100 text-sky-800 font-medium border border-sky-200 transition cursor-pointer"
          >
            Use Camera
          </button>
        </div>
      </motion.div>

      {/* Preview & Scan Action */}
      <AnimatePresence>
        {file && (
          <motion.div
            initial={reducedMotion ? false : { opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200 space-y-4"
          >
            <div className="flex items-center justify-between gap-4">
              <div className="min-w-0">
                <p className="font-medium text-slate-800 truncate">{file.name}</p>
                <p className="text-xs text-slate-500">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <button
                type="button"
                disabled={isScanning}
                onClick={handleScan}
                className="px-6 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-white font-semibold transition cursor-pointer"
              >
                {isScanning ? "Scanning..." : "Scan Report"}
              </button>
            </div>

            {previewUrl && (
              <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-slate-50 max-h-72 flex items-center justify-center">
                <img
                  src={previewUrl}
                  alt="Report preview"
                  className="max-h-72 object-contain"
                />
                {isScanning && !reducedMotion && (
                  <motion.div
                    initial={{ top: "0%" }}
                    animate={{ top: ["0%", "95%", "0%"] }}
                    transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                    className="absolute left-0 right-0 h-1 bg-teal-500/80 shadow-[0_0_12px_rgba(20,184,166,0.9)]"
                  />
                )}
              </div>
            )}

            {isScanning && (
              <div className="space-y-2 pt-2">
                {STEPS.map((label, idx) => (
                  <div
                    key={label}
                    className={`flex items-center gap-2 text-sm ${
                      idx <= stepIndex ? "text-teal-700 font-medium" : "text-slate-400"
                    }`}
                  >
                    <span
                      className={`w-2 h-2 rounded-full ${
                        idx <= stepIndex ? "bg-teal-500" : "bg-slate-300"
                      }`}
                    />
                    {label}
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error */}
      {error && (
        <div className="rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Real OCR Output & Extracted Table */}
      {result && (
        <motion.div
          initial={reducedMotion ? false : { opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          <ExtractedTable items={result.extracted_items} />
          <SaveNudgeCard />

          <div className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-800">
                Extracted Report Text
              </h2>
              <span className="text-xs text-slate-500">
                {result.ocr_text.length} characters
              </span>
            </div>
            <pre className="whitespace-pre-wrap text-sm text-slate-700 bg-slate-50 p-4 rounded-xl border border-slate-200 max-h-80 overflow-y-auto font-mono">
              {result.ocr_text || "No readable text found in this file."}
            </pre>
          </div>
        </motion.div>
      )}
    </div>
  );
}
