#!/usr/bin/env python3
"""
Startup script for Justice Gang Compliance Agents backend.
"""

import os
import sys
import uvicorn
from dotenv import load_dotenv

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    reload = os.getenv("ENVIRONMENT", "development") == "development"
    log_level = os.getenv("LOG_LEVEL", "info").lower()
    
    print(f"🚀 Starting Justice Gang Agents server on {host}:{port}")
    print(f"📊 Health check: http://{host}:{port}/api/health")
    print(f"🛡️  Compliance API: http://{host}:{port}/api/compliance")
    print(f"📚 API Docs: http://{host}:{port}/docs")
    
    uvicorn.run(
        "src.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level=log_level
    )
