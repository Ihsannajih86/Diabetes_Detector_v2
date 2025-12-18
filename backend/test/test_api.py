import pytest

try:
	from backend.app import create_app
except Exception:
	# Allow running tests from package root as well
	import sys
	from pathlib import Path
	root = Path(__file__).resolve().parents[1]
	if str(root) not in sys.path:
		sys.path.insert(0, str(root))
	from backend.app import create_app


def test_ping():
	app = create_app()
	client = app.test_client()
	rv = client.get("/_ping")
	assert rv.status_code == 200
	assert rv.get_json() == {"status": "ok"}
