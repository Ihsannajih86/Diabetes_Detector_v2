"""Random Forest model placeholder.

This module provides a minimal stable API so imports succeed even when
the Random Forest implementation is not available yet.
"""
from pathlib import Path

def train_and_save(*args, **kwargs):
	raise NotImplementedError("RandomForest model not implemented")

def load_bundle():
	raise FileNotFoundError("RandomForest model not trained")

def predict_single(payload: dict):
	raise FileNotFoundError("RandomForest model not trained")
