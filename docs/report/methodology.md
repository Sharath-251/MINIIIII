# Methodology

1. **OCR & Preprocessing:** OpenCV (grayscale, denoise, CLAHE contrast, deskew) followed by Tesseract OCR and in-memory PyMuPDF rendering for PDFs.
2. **Extraction & Range Check:** Regex-based test name, value, unit, and range parsing normalized against `reference_ranges.json` with `low`, `normal`, `borderline`, `high`, and `critical` flags.
3. **Grounded LLM Explanation:** Swappable `LLMAdapter` (Gemini for dev, Ollama for self-hosted inference) prompted strictly on extracted values.
4. **Security & Access Control:** Argon2id password hashing, JWT + `httpOnly` refresh cookies, AES-256-GCM per-user DEK envelope encryption, and central `has_access()` checks for doctor grants.
5. **Federated Learning Simulation:** PyTorch MLP on 512-dim hashed character n-grams trained on synthetic OCR lines with Dirichlet non-IID partitioning and a pairwise-masking secure aggregation demo.
