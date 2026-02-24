# Financial Document Analyzer - How to Run

## Prerequisites
- Python 3.13 (with venv313 virtual environment)
- Redis Cloud account (already configured)

## Running the Application

You need to run **TWO** separate terminals:

### Terminal 1: Start the Celery Worker
```
cd c:/Users/harsh/Downloads/financial-document-analyzer-debug
financial-document-analyzer-debug\run_worker.bat
```

### Terminal 2: Start the FastAPI Server
```
cd c:/Users/harsh/Downloads/financial-document-analyzer-debug
financial-document-analyzer-debug\run_server.bat
```

## Using the Application

1. Open your browser to: **http://localhost:8000/docs**
2. You'll see the Swagger UI with API endpoints
3. Click on `/analyze` endpoint
4. Click "Try it out"
5. Upload a PDF file (there's a sample in `data/TSLA-Q2-2025-Update.pdf`)
6. Enter a query like "Analyze the financial performance"
7. Click "Execute"
8. Copy the `task_id` from the response
9. Check status at: `/status/{task_id}`

## API Endpoints

- `GET /` - Health check
- `GET /health` - Detailed health status
- `POST /analyze` - Upload and analyze PDF document
- `GET /status/{task_id}` - Get analysis status and results
- `GET /analyses` - List all analyses
- `DELETE /analyses/{task_id}` - Delete an analysis
