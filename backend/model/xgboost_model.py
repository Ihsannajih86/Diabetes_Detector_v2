"""XGBoost model placeholder.

Minimal API stub so imports don't break when XGBoost is not implemented.
"""

def train_and_save(*args, **kwargs):
	raise NotImplementedError("XGBoost model not implemented")

def load_bundle():
	raise FileNotFoundError("XGBoost model not trained")

def predict_single(payload: dict):
	raise FileNotFoundError("XGBoost model not trained")

