# Backend Server

## Starting the Server

You have two options to start the backend server:

### Option 1: Using Python (Recommended)
```bash
cd backend
set GROQ_API_KEY=your_groq_api_key_here   # PowerShell: $env:GROQ_API_KEY="..."
python app.py
```
This will start the server on **port 5000** with auto-reload enabled.

### Option 2: Using Uvicorn directly
```bash
cd backend
uvicorn app:app --reload --port 5000 --host 0.0.0.0
```
**Note:** You must specify `--port 5000` because uvicorn defaults to port 8000.

## Server Information
- **Host:** 0.0.0.0 (accessible from all network interfaces)
- **Port:** 5000
- **API URL:** http://localhost:5000
- **Auto-reload:** Enabled (automatically restarts on code changes)
- **Groq Key:** Required in env var `GROQ_API_KEY` for enhanced AI analysis

## API Endpoints
- `GET /` - Health check
- `POST /predict_failure` - Predict binary failure (0 or 1)
- `POST /predict_failure_type` - Predict failure type (multiclass)

## Testing
Once the server is running, you can test it by visiting:
- http://localhost:5000 (should show `{"status": "API is running"}`)

