"""
Financial Document Analyzer - Main Application
A comprehensive financial document analysis system using CrewAI multi-agent architecture.
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import json
import asyncio
from datetime import datetime
from typing import Optional

# Database imports
from sqlalchemy import create_engine, Column, String, JSON, DateTime, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# CrewAI imports
from crewai import Crew, Process
from agents import financial_extractor, financial_analyst, risk_assessor
from task import extract_financial_data, analyze_financial_performance, assess_risks

# ==================== DATABASE SETUP ====================
DATABASE_URL = "sqlite:///./financial_analyzer.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class AnalysisRecord(Base):
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String, unique=True, index=True)
    filename = Column(String)
    query = Column(String)
    analysis_result = Column(JSON)
    status = Column(String, default="pending")
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# ==================== CELERY SETUP ====================
from celery import Celery

# Redis URL (using Redis Cloud)
REDIS_URL = "redis://default:BdSpRlzF9sVjcTbfW9Z5LZxML3d3GsdS@redis-14527.crce281.ap-south-1-3.ec2.cloud.redislabs.com:14527"
celery_app = Celery(
    "financial_analyzer",
    broker=REDIS_URL,
    backend=REDIS_URL
)

@celery_app.task(bind=True)
def process_financial_document(self, task_id: str, file_path: str, query: str):
    """Background task to process financial document"""
    db = SessionLocal()
    try:
        # Update status to processing
        analysis = db.query(AnalysisRecord).filter(AnalysisRecord.task_id == task_id).first()
        if analysis:
            analysis.status = "processing"
            db.commit()
        
        # Run the Crew analysis
        financial_crew = Crew(
            agents=[financial_extractor, financial_analyst, risk_assessor],
            tasks=[extract_financial_data, analyze_financial_performance, assess_risks],
            process=Process.sequential,
            verbose=True
        )
        
        result = financial_crew.kickoff(inputs={
            'query': query,
            'file_path': file_path
        })
        
        # Parse result and store
        result_str = str(result)
        
        # Try to parse as JSON, if fails, wrap in JSON structure
        try:
            # Try to extract JSON from the result
            if "{" in result_str and "}" in result_str:
                json_start = result_str.find("{")
                json_end = result_str.rfind("}") + 1
                json_str = result_str[json_start:json_end]
                parsed_result = json.loads(json_str)
            else:
                parsed_result = {
                    "summary": result_str[:500],
                    "raw_output": result_str
                }
        except:
            parsed_result = {
                "summary": result_str[:500],
                "raw_output": result_str
            }
        
        # Update database with result
        analysis = db.query(AnalysisRecord).filter(AnalysisRecord.task_id == task_id).first()
        if analysis:
            analysis.analysis_result = parsed_result
            analysis.status = "complete"
            db.commit()
        
        return {"status": "complete", "result": parsed_result}
        
    except Exception as e:
        # Update status to failed
        analysis = db.query(AnalysisRecord).filter(AnalysisRecord.task_id == task_id).first()
        if analysis:
            analysis.status = "failed"
            analysis.analysis_result = {"error": str(e)}
            db.commit()
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()

# ==================== FASTAPI APP ====================
app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis with multi-agent Crew system",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== DATABASE HELPERS ====================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_analysis_record(task_id: str, filename: str, query: str):
    """Create a new analysis record in the database"""
    db = SessionLocal()
    try:
        analysis = AnalysisRecord(
            task_id=task_id,
            filename=filename,
            query=query,
            analysis_result=None,
            status="pending"
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        return analysis
    finally:
        db.close()

def get_analysis_by_task_id(task_id: str):
    """Get analysis record by task_id"""
    db = SessionLocal()
    try:
        return db.query(AnalysisRecord).filter(AnalysisRecord.task_id == task_id).first()
    finally:
        db.close()

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Financial Document Analyzer API v2.0 is running",
        "status": "healthy",
        "features": [
            "Multi-agent CrewAI analysis",
            "SQLite database storage",
            "Background task processing with Celery"
        ]
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "redis": "configured"
    }

@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document")
):
    """
    Analyze a financial document (PDF).
    
    Returns task_id for checking status later.
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Validate query
    if not query or query.strip() == "":
        query = "Analyze this financial document"
    
    # Generate task_id
    task_id = str(uuid.uuid4())
    
    # Save uploaded file
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save the uploaded file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Create database record
        create_analysis_record(
            task_id=task_id,
            filename=file.filename,
            query=query
        )
        
        # Queue the background task
        process_financial_document.delay(task_id, file_path, query)
        
        return {
            "status": "success",
            "message": "Document submitted for analysis",
            "task_id": task_id
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing financial document: {str(e)}"
        )

@app.get("/status/{task_id}")
async def get_analysis_status(task_id: str):
    """
    Get the status and result of an analysis task.
    
    Returns:
        - task_id: The unique task identifier
        - status: pending | processing | complete | failed
        - result: The analysis result (when complete)
        - filename: The original filename
        - query: The analysis query
        - timestamp: When the task was created
    """
    analysis = get_analysis_by_task_id(task_id)
    
    if not analysis:
        raise HTTPException(
            status_code=404, 
            detail=f"Task not found with task_id: {task_id}"
        )
    
    return {
        "task_id": analysis.task_id,
        "status": analysis.status,
        "filename": analysis.filename,
        "query": analysis.query,
        "result": analysis.analysis_result,
        "timestamp": analysis.timestamp.isoformat() if analysis.timestamp else None
    }

@app.get("/analyses")
async def list_analyses(limit: int = 10):
    """List all analysis records"""
    db = SessionLocal()
    try:
        analyses = db.query(AnalysisRecord).order_by(
            AnalysisRecord.timestamp.desc()
        ).limit(limit).all()
        
        return {
            "analyses": [
                {
                    "task_id": a.task_id,
                    "filename": a.filename,
                    "query": a.query,
                    "status": a.status,
                    "timestamp": a.timestamp.isoformat() if a.timestamp else None
                }
                for a in analyses
            ]
        }
    finally:
        db.close()

@app.delete("/analyses/{task_id}")
async def delete_analysis(task_id: str):
    """Delete an analysis record"""
    db = SessionLocal()
    try:
        analysis = db.query(AnalysisRecord).filter(AnalysisRecord.task_id == task_id).first()
        if not analysis:
            raise HTTPException(status_code=404, detail="Task not found")
        
        db.delete(analysis)
        db.commit()
        
        return {"status": "success", "message": "Analysis deleted"}
    finally:
        db.close()

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
