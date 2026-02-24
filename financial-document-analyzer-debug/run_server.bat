@echo off
REM Batch script to start the FastAPI server
cd /d "%~dp0financial-document-analyzer-debug"
call ..\venv313\Scripts\activate.bat
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
