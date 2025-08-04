from dotenv import load_dotenv
import os

# Load environment variables FIRST, before any other imports
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Import services AFTER loading env vars
from backend.services.gmail_service import router as gmail_router
from backend.services.calendar_service import router as calendar_router
from backend.services.notion_service import router as tasks_router
from backend.services.document_service import router as docs_router

app = FastAPI(
    title="WorkFlow Copilot API",
    description="Multi-agent system for daily digital workflow automation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(gmail_router, prefix="/agent/email")
app.include_router(calendar_router, prefix="/agent/calendar") 
app.include_router(tasks_router, prefix="/agent/tasks")
app.include_router(docs_router, prefix="/agent/documents")

@app.get("/")
async def root():
    return {
        "message": "WorkFlow Copilot API is running!",
        "langflow_url": f"http://localhost:{os.getenv('LANGFLOW_PORT', 7860)}",
        "status": "active"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)