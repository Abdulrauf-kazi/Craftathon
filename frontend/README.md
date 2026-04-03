1. Start backend (FastAPI)
cd D:\Craftathon\backend
py -m venv .venv

Install deps:
pip install -r requirements.txt

Run API:
uvicorn main:app --reload --host 0.0.0.0 --port 8000

Backend will be available at http://localhost:8000
Health check: http://localhost:8000/health

2. Start frontend (React + Vite)
cd D:\Craftathon\frontend
npm install
npm run dev
Frontend will be available at http://localhost:5173

Open app
Visit http://localhost:5173 in your browser.
The frontend is already configured to call http://localhost:8000 by default.