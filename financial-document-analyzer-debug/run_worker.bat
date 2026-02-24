@echo off
REM Batch script to start the Celery worker
cd /d "%~dp0financial-document-analyzer-debug"
call ..\venv313\Scripts\activate.bat
python -m celery -A main.celery_app worker --loglevel=info --config=celeryconfig
