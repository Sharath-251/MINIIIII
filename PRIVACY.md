# Privacy & Data Handling

MediLens is designed with a privacy-first architecture for handling sensitive medical documents.

## Core Commitments
- **Guest data in memory only:** Uploaded reports and extracted text for guest sessions are processed in memory only and are not persisted to disk or databases.
- **No logging of report content:** Application logs must never record raw report text, OCR output, patient identifiers, or extracted medical values.
- **No training on user data:** User-uploaded reports and queries are never used to train or fine-tune models.
- **Encryption plan:**
  - **In transit:** Enforce TLS/HTTPS for all client-server and internal service communication in deployed environments.
  - **At rest (if persistence is added later):** Encrypt stored artifacts using AES-256 with managed keys and strict per-user access controls.
