# MediLens

An accessible, privacy-first medical report explainer that turns complex lab and clinical documents into clear, plain-language insights.

**Status:** Project complete

## Running Locally (Windows)

### Single-Host Run (Recommended)
Run: `npm run app`, then open `http://localhost:8000`

### Backend (Manual)
```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

### Frontend
```powershell
cd frontend
npm run dev
```
- App: http://localhost:5173
