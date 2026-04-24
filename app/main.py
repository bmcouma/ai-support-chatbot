from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.routes.chat import router as chat_router
from app.core.logger import logger

app = FastAPI(
    title="AI Customer Support Backend",
    description="Stateful AI support backend with deterministic guardrails, FAQ shortcutting, and escalation handling.",
    version="1.0.0",
)

# CORS middleware — allows frontend to communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Register routes
app.include_router(chat_router, prefix="/api", tags=["Support Chat"])


@app.get("/", include_in_schema=False)
async def serve_frontend():
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.get("/health", tags=["System"])
async def health_check():
    logger.info("Health check requested")
    return {"status": "ok", "service": "AI Customer Support Backend", "version": "1.0.0"}
