import json
from datetime import datetime
from pathlib import Path


def save_model_meta(
    meta_path: str,
    model_name: str,
    algorithm: str,
    features: list,
    target: str,
    accuracy: float,
    auc: float,
    confusion_matrix: list,
    best_params: dict,
    used_smote: bool,
    used_calibration: bool,
    model_path: str,
    feature_importances: dict
):
    """
    Menyimpan metadata model ke file JSON.

    Format metadata seragam untuk semua algoritma:
    - Decision Tree
    - Random Forest
    - XGBoost
    """

    # siapkan struktur metadata
    meta = {
        "model_name": model_name,
        "algorithm": algorithm,
        "model_version": "v1",
        "features": features,
        "target": target,
        "test_accuracy": accuracy,
        "roc_auc": auc,
        "confusion_matrix": confusion_matrix,
        "trained_at": datetime.utcnow().isoformat() + "Z",
        "best_params": best_params if isinstance(best_params, dict) else None,
        "used_smote": bool(used_smote),
        "used_calibration": bool(used_calibration),
        "model_path": str(Path(model_path).resolve()),
        "feature_importances": feature_importances,
    }

    # pastikan folder metadata ada
    meta_file = Path(meta_path)
    meta_file.parent.mkdir(parents=True, exist_ok=True)

    # tulis ke file JSON
    try:
        with meta_file.open("w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)
        return meta

    except Exception as e:
        print(f"⚠️ Warning: gagal menyimpan metadata ke {meta_path}: {e}")
        return None
