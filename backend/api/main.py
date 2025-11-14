import os
import sys
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.option_chain_service import app as option_chain_app

app = FastAPI()

app.mount("/api", option_chain_app)
# Note: Static files should be served by frontend server in production
# This is for development/testing only
if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(__file__)), "../frontend/public")):
    app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), "../frontend/public"), html=True), name="static")
