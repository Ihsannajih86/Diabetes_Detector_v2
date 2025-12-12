# Backend/config.py
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Prefer backend/data and backend/models if they exist; fall back to project-root/data and project-root/models
ROOT_DATA = os.path.join(BASE_DIR, "data")
BACKEND_DATA = os.path.join(BASE_DIR, "backend", "data")
DATA_DIR = BACKEND_DATA if os.path.isdir(BACKEND_DATA) else ROOT_DATA

ROOT_MODELS = os.path.join(BASE_DIR, "models")
BACKEND_MODELS = os.path.join(BASE_DIR, "backend", "models")
MODELS_DIR = BACKEND_MODELS if os.path.isdir(BACKEND_MODELS) else ROOT_MODELS

DIABETES_CSV = os.path.join(DATA_DIR, "diabetes.csv")
MODEL_BUNDLE_PATH = os.path.join(MODELS_DIR, "decision_tree_bundle.pkl")
MODEL_META_PATH = os.path.join(MODELS_DIR, "decision_tree_meta.json")

# defaults
DEFAULT_TEST_SIZE = 0.25
DEFAULT_RANDOM_STATE = 42

# server defaults (used by runners)
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8001

def ensure_dirs():
    """Create DATA_DIR and MODELS_DIR if they don't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)

# Ensure directories on import (safe)
try:
    ensure_dirs()
except Exception:
    pass
