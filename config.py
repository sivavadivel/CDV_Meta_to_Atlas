# my_dataviz_atlas_pipeline/config.py
import os
from dotenv import load_dotenv

load_dotenv(".env", override=True) # Load environment variables from .env file

# --- Atlas API Configuration ---
ATLAS_BASE_URL = os.environ.get("ATLAS_BASE_URL")
ATLAS_USERNAME = os.environ.get("ATLAS_USERNAME")
ATLAS_PASSWORD = os.environ.get("ATLAS_PASSWORD")
ATLAS_NAMESPACE_NAME = os.environ.get("ATLAS_NAMESPACE_NAME")

# --- DataViz API Configuration ---
DATAVIZ_BASE_URL = os.environ.get("DATAVIZ_BASE_URL")
DATAVIZ_API_KEY = os.environ.get("DATAVIZ_API_KEY")

# --- Validation (Crucial for scheduled jobs) ---
def validate_config():
    if not DATAVIZ_API_KEY:
        raise ValueError("DATAVIZ_API_KEY environment variable not set. Please set it in .env or shell.")
    if not ATLAS_USERNAME or not ATLAS_PASSWORD:
        raise ValueError("ATLAS_USERNAME or ATLAS_PASSWORD environment variables not set. Please set them in .env or shell.")

# Call validation on import to ensure dependencies are met
validate_config()