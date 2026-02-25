import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from supabase import create_client

from src.routes import health, compliance, chat, github

# Load environment variables
load_dotenv("backend_python/.env")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    error: str
    message: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events.
    """
    # Startup
    logger.info("🚀 Regeolation Agents server starting up...")
    yield
    # Shutdown
    logger.info("👋 Regeolation Agents server shutting down...")


# Create FastAPI application
app = FastAPI(
    title="ReGeoLated Compliance Agent by Regeolation",
    description="AI-powered compliance analysis for geo-specific regulatory requirements",
    version="0.1.0",
    lifespan=lifespan
)

# Security middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])  # Configure as needed

# CORS configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent error format."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error="HTTP Exception",
            message=exc.detail
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with consistent error format."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Don't expose internal errors in production
    message = str(exc) if os.getenv("ENVIRONMENT") == "development" else "Something went wrong"
    
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            message=message
        ).dict()
    )


routers = [
    (health.router, "/health", ["health"]),
    (compliance.router, "/compliance", ["compliance"]),
    (chat.router, "/chat", ["chat"]),
    (github.router, "/github", ["github"]),
]

for router, path, tags in routers:
    app.include_router(router, prefix=f"/api{path}", tags=tags)

# 404 handler
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def catch_all(request: Request, path: str):
    """Catch-all route for undefined endpoints."""
    raise HTTPException(status_code=404, detail="Route not found")


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"🚀 Regeolation Agents server starting on {host}:{port}")
    logger.info(f"📊 Health check: http://{host}:{port}/api/health")
    logger.info(f"🛡️  Compliance API: http://{host}:{port}/api/compliance")
    logger.info(f"💬 Chat API: http://{host}:{port}/api/chat")
    logger.info(f"🐙 GitHub API: http://{host}:{port}/api/github")
    
    uvicorn.run(
        "src.main:app",
        host=host,
        port=port,
        reload=os.getenv("ENVIRONMENT") == "development",
        log_level="info"
    )
