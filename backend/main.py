#!/usr/bin/env python3
"""
Option Chain Analysis Backend Server
Main entry point for the FastAPI application
"""

import uvicorn
from api.main import app

def main():
    """Start the FastAPI server"""
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()