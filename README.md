# NetBoost OS

A local network monitoring dashboard built with FastAPI and a static frontend.

## Run

```powershell
python -m pip install -r requirements.txt
cd backend
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000.
