# EcoScan AI – Smart Waste Identification & Segregation

**EcoScan AI** is a complete full-stack AI-powered web application that lets users scan or upload waste images using their mobile camera or computer, runs **real deep learning inference**, identifies the material across **8 waste categories**, and delivers confidence scores, recycling possibility, color-coded bin guidance, disposal instructions, analytics, and nearby recycling centers.

## Features
- **8 Waste Categories**: Dry, Wet, Paper, Plastic, Metal, Glass, E-Waste, Hazardous Waste
- **Mobile & Desktop Camera Scanner**: Live `getUserMedia` camera capture, flip camera, drag-and-drop image upload, AI processing overlay
- **Real AI Vision Engine (Zero Fake Predictions)**:
  - Tier 1: Custom fine-tuned **YOLOv8** (`ai_model/models/best.pt`)
  - Tier 2: Custom fine-tuned **PyTorch 8-Class Classifier** (`ai_model/models/best_waste_model.pt`)
  - Tier 3: Pretrained **MobileNetV3-Large (ImageNet-1k)** — works out of the box!
  - Honest low-confidence / blank / blurry rejection: *"Unable to identify – Please scan again"*
- **Results & Downloadable Reports**: Uploaded image, top-3 model predictions, confidence bar, bin badge, recycling steps, JSON/TXT export, Print/PDF report
- **Analytics Dashboard**: Total scans, Dry/Wet/E-Waste counts, Recharts bar & pie charts, searchable/filterable scan history, delete, CSV export
- **Nearby Recycling Centre Locator**: Live OpenStreetMap Overpass API + geolocation & city search
- **Admin Dashboard**: Live AI model health, database & storage status, moderation table, contact form inbox
- **Dark & Light Mode**: Persistent theme toggle with green/white/light-blue eco design system
- **Cloud-Ready Persistence**: MongoDB Atlas OR Firebase Firestore (+ automatic zero-config SQLite fallback for local dev) and optional Cloudinary image storage

## Folder Structure
```text
ecoscan-ai/
├── frontend/     # React.js + Vite + Axios + Recharts + Lucide Icons (Vercel-ready)
├── backend/      # Python FastAPI REST API + AI classifier + tests (Render-ready)
├── ai_model/     # PyTorch & YOLOv8 fine-tuning, evaluation scripts & dataset guide
├── database/     # Unified MongoDB Atlas / Firebase Firestore / SQLite manager & schemas
└── README.md
```

## Quick Start in VS Code

### 1. Start the Backend (FastAPI + Real AI Model)
Open a terminal in VS Code:
```bash
cd backend
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload --port 8000
```
- API Docs (Swagger): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/health`

*(On the very first run, torchvision downloads the ~21 MB pretrained MobileNetV3-Large weights automatically once.)*

### 2. Start the Frontend (React + Vite)
Open a **second** terminal in VS Code:
```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```
Open **`http://localhost:5173`** in your browser!

### 3. Run Automated Backend Tests
```bash
pytest backend/tests/test_api.py -v
```

## API Endpoints
| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | Backend, AI model, DB & storage health check |
| `GET` | `/api/categories` | All 8 waste categories with bin & disposal guides |
| `POST` | `/api/scan` | Upload image (`multipart/form-data`), classify & save |
| `GET` | `/api/history` | Retrieve scan history (`?limit=50&category=...`) |
| `GET` | `/api/history/{id}` | Retrieve a single scan report |
| `DELETE` | `/api/history/{id}` | Delete a scan record |
| `GET` | `/api/stats` | Aggregated counts & averages for dashboard |
| `POST` | `/api/contact` | Submit contact form inquiry |
| `GET` | `/api/contact` | List contact submissions (Admin inbox) |

## Cloud Deployment

### Deploy Database (MongoDB Atlas or Firebase)
See [database/README.md](database/README.md) for step-by-step setup.

### Deploy Backend to Render
1. Push this repo to GitHub.
2. In Render, create a **New Web Service** connected to your repo (or Blueprint using `backend/render.yaml`).
3. Build command: `pip install -r backend/requirements.txt`
4. Start command: `uvicorn main:app --app-dir backend --host 0.0.0.0 --port $PORT`
5. Add environment variables (`DB_PROVIDER`, `MONGODB_URI`, `CORS_ORIGINS`, optional `CLOUDINARY_*`).

### Deploy Frontend to Vercel
1. Import the repo into Vercel and set **Root Directory** to `frontend`.
2. Framework preset: **Vite** (`npm run build`, output `dist`).
3. Set environment variable `VITE_API_BASE_URL` to your deployed Render URL (e.g. `https://ecoscan-ai-backend.onrender.com`).
4. Deploy! (`frontend/vercel.json` handles React Router SPA refreshes automatically.)

## Custom AI Model Training
See [ai_model/README.md](ai_model/README.md) for datasets (Garbage Classification 12-class, TrashNet, TACO) and commands to fine-tune PyTorch (`train_classifier.py`) or YOLOv8 (`train_yolo.py`).
