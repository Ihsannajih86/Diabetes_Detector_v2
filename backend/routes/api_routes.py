# pyright: reportMissingModuleSource=false
# backend/routes/api_routes.py

from flask import Blueprint, request, jsonify, current_app, send_file
import pandas as pd
from pathlib import Path
import json
import tempfile
import os
import sys
import subprocess
from subprocess import TimeoutExpired

# ---------------------------------------------------------
# INTERNAL IMPORTS
# ---------------------------------------------------------
from ..config import DIABETES_CSV, MODEL_META_PATH
from ..model.decision_tree_model import train_and_save, predict_single
from ..model.preprocess import ALL_FEATURES
from ..model.utils import log_prediction

api_bp = Blueprint("api", __name__, url_prefix="/api")

# =========================================================
# BASIC ENDPOINTS
# =========================================================

@api_bp.route("/features", methods=["GET"])
def features():
    return jsonify({"features": ALL_FEATURES})


@api_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# =========================================================
# DATASET LOADER
# =========================================================

def _read_dataset(path_override: str | None = None):
    paths_tried = []

    if path_override:
        p = Path(path_override)
        paths_tried.append(str(p))
        if p.exists():
            return pd.read_csv(p)

    if DIABETES_CSV:
        p = Path(DIABETES_CSV)
        paths_tried.append(str(p))
        if p.exists():
            return pd.read_csv(p)

    for cand in (Path("backend/data/diabetes.csv"), Path("data/diabetes.csv")):
        paths_tried.append(str(cand))
        if cand.exists():
            return pd.read_csv(cand)

    raise FileNotFoundError(f"Dataset not found. Tried: {paths_tried}")


# =========================================================
# TRAIN MODEL
# =========================================================

@api_bp.route("/train", methods=["POST"])
def train():
    data = request.get_json(silent=True) or {}
    test_size = float(data.get("test_size", 0.25))
    random_state = int(data.get("random_state", 42))
    data_override = data.get("data")

    try:
        df = _read_dataset(data_override)
        meta = train_and_save(df, test_size=test_size, random_state=random_state)
        return jsonify({"status": "trained", "meta": meta})
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        current_app.logger.exception("Train error")
        return jsonify({"error": str(e)}), 500


# =========================================================
# MODEL INFO
# =========================================================

@api_bp.route("/model-info", methods=["GET"])
def model_info():
    if MODEL_META_PATH and Path(MODEL_META_PATH).exists():
        try:
            with open(MODEL_META_PATH, "r", encoding="utf-8") as f:
                return jsonify(json.load(f))
        except Exception:
            current_app.logger.exception("Failed to read model meta")

    return jsonify({"status": "no_model"})


# =========================================================
# PREDICT
# =========================================================

@api_bp.route("/predict", methods=["POST"])
def predict():
    body = request.get_json(silent=True)

    if not isinstance(body, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    payload, missing = {}, []

    for f in ALL_FEATURES:
        for key in body:
            if key.lower() == f.lower():
                payload[f] = body[key]
                break
        else:
            missing.append(f)

    if missing:
        return jsonify({"error": f"Missing features: {missing}"}), 400

    try:
        out = predict_single(payload)
        try:
            log_prediction(
                payload,
                int(out.get("prediction", 0)),
                float(out.get("probability", 0.0))
            )
        except Exception:
            pass
        return jsonify(out)

    except FileNotFoundError:
        return jsonify({"error": "Model not trained yet"}), 400
    except Exception as e:
        current_app.logger.exception("Predict error")
        return jsonify({"error": str(e)}), 500


# =========================================================
# GENERATE PREDICTION PDF
# =========================================================

@api_bp.route("/generate-pdf", methods=["POST"])
def generate_prediction_pdf():
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.lib.utils import ImageReader
        from io import BytesIO
        try:
            import matplotlib.pyplot as plt
        except Exception:
            plt = None
    except ImportError as e:
        return jsonify({"error": f"PDF dependencies missing: {e}"}), 500

    try:
        data = request.get_json(silent=True) or {}
        if not data:
            return jsonify({"error": "No data provided"}), 400

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            pdf_path = tmp.name

        c = canvas.Canvas(pdf_path, pagesize=A4)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, 800, "Laporan Prediksi Diabetes Mellitus")
        c.save()

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        os.unlink(pdf_path)

        return send_file(
            BytesIO(pdf_bytes),
            as_attachment=True,
            download_name="laporan_prediksi_diabetes.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:
        current_app.logger.exception("PDF generation error")
        return jsonify({"error": str(e)}), 500


# =========================================================
# DOWNLOAD MODEL REPORT
# =========================================================

@api_bp.route("/download-model-report", methods=["GET"])
def download_model_report():
    try:
        script_path = Path(__file__).resolve().parents[2] / "scripts" / "export_pdf.py"
        if not script_path.exists():
            return jsonify({"error": "PDF export script not found"}), 404

        scripts_dir = script_path.parent
        if str(scripts_dir) not in sys.path:
            sys.path.insert(0, str(scripts_dir))

        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            cwd=scripts_dir,
            timeout=120
        )

        if result.returncode != 0:
            return jsonify({"error": result.stderr or "PDF generation failed"}), 500

        pdf_path = scripts_dir.parent / "model_evaluation_report.pdf"
        if not pdf_path.exists():
            return jsonify({"error": "PDF generated but not found"}), 500

        return send_file(
            str(pdf_path),
            as_attachment=True,
            download_name="laporan_evaluasi_model_diabetes.pdf",
            mimetype="application/pdf"
        )

    except TimeoutExpired:
        return jsonify({"error": "PDF generation timeout"}), 500
    except Exception as e:
        current_app.logger.exception("Model report error")
        return jsonify({"error": str(e)}), 500
