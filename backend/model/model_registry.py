import json
from pathlib import Path
from datetime import datetime

META_DIR = Path("backend/models")

def save_meta(model_name, algo_name, features, acc, auc, cm, best_params, used_smote, used_calibration, fi_map):
    """Simpan metadata ke file JSON sesuai nama algoritma."""
    
    meta = {
        "model_name": model_name,
        "algorithm": algo_name,
        "model_version": "v1",
        "features": features,
        "test_accuracy": acc,
        "roc_auc": auc,
        "confusion_matrix": cm,
        "trained_at": datetime.utcnow().isoformat() + "Z",
        "best_params": best_params,
        "used_smote": bool(used_smote),
        "used_calibration": bool(used_calibration),
        "feature_importances": fi_map,
        "model_path": str((META_DIR / f"{algo_name}_bundle.pkl").resolve())
    }

    # Path metadata file
    meta_path = META_DIR / f"{algo_name}_meta.json"

    # Pastikan folder ada
    META_DIR.mkdir(parents=True, exist_ok=True)

    # Tulis metadata
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print(f"[META SAVED] {meta_path}")
