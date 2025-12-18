# Backend/config.py
import os
from pathlib import Path

# Base project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# =========================
# DATA DIRECTORY
# =========================
DATA_DIR = BASE_DIR / "backend" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# MODELS DIRECTORY (FIXED)
# =========================
MODELS_DIR = BASE_DIR / "backend" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# FILE PATHS
# =========================
DIABETES_CSV = DATA_DIR / "diabetes.csv"

MODEL_BUNDLE_PATH = MODELS_DIR / "decision_tree_bundle.pkl"
MODEL_META_PATH   = MODELS_DIR / "decision_tree_meta.json"

# =========================
# DEFAULTS
# =========================
DEFAULT_TEST_SIZE = 0.25
DEFAULT_RANDOM_STATE = 42

# =========================
# SERVER
# =========================
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8001


def ensure_dirs():
	"""Create data and models directories if missing.

	This helper is imported-and-called from `backend.__init__` (optional).
	"""
	try:
		DATA_DIR.mkdir(parents=True, exist_ok=True)
	except Exception:
		pass
	try:
		MODELS_DIR.mkdir(parents=True, exist_ok=True)
	except Exception:
		pass
