from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from .routers import chat, documents
from .services.rag_service import rag_service
from .utils.file_utils import ensure_directories

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="AI Chatbot RAG API",
    description="API cho hệ thống AI Chatbot RAG quản lý tài liệu",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure required directories exist
ensure_directories()

# RAG service is already initialized as a global instance

# Include routers
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(documents.router, prefix="/api", tags=["documents"])

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "AI Chatbot RAG API is running"}

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "AI Chatbot RAG API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    print("🚀 Starting AI Chatbot RAG API...")
    print("📚 Initializing RAG service...")
    await rag_service.initialize()
    print("✅ RAG service initialized successfully")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 Shutting down AI Chatbot RAG API...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "False").lower() == "true"
    )
