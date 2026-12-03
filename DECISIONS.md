# Architecture & Technology Decisions

## Chosen Stack
- **Frontend:** React + TypeScript + Vite + Tailwind CSS + Framer Motion + Lottie (`lottie-react`)
- **Backend:** Python 3.11+ with FastAPI and Uvicorn
- **OCR:** Tesseract OCR
- **LLM Integration:** Swappable adapter pattern
- **Federated Learning:** Simulation environment in `federated/`

## Why Framer Motion + Lottie for Animation
- **Framer Motion** provides declarative, physics-based UI transitions, layout animations, and built-in `prefers-reduced-motion` support for accessible medical interfaces.
- **Lottie (`lottie-react`)** enables lightweight, crisp vector animations (e.g., loading states, scan feedback, calming visual cues) without heavy video or GIF assets.

## Why FastAPI
- High performance async Python framework with automatic OpenAPI/Swagger documentation (`/docs`), strong typing via Pydantic, and clean dependency injection for adapters and services.

## Why Tesseract for OCR
- Open-source, locally runnable, zero external data transmission during text extraction, and well-suited for structured document and lab report text extraction.

## LLM Behind a Swappable Adapter
- All LLM calls go through a clean adapter interface so development can use local or API-based models while **production must use self-hosted inference** to keep sensitive medical data within controlled infrastructure.

## Federated Learning Will Be a Simulation
- Federated learning will be implemented as a local simulation in `federated/` to demonstrate privacy-preserving model updates across simulated clients without real patient data.
