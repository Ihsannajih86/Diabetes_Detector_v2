# backend/model/decision_tree_model.py
import os
import json
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
import numpy as np

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score, roc_auc_score, confusion_matrix

from ..config import (
    MODEL_BUNDLE_PATH,
    MODEL_META_PATH,
    DEFAULT_TEST_SIZE,
    DEFAULT_RANDOM_STATE,
    DIABETES_CSV
)

from .preprocess import Preprocessor, ALL_FEATURES, TARGET


# =========================================================
# Helper
# =========================================================
def _ensure_model_dirs():
    p = Path(MODEL_BUNDLE_PATH)
    p.parent.mkdir(parents=True, exist_ok=True)


def _read_input_data(data):
    if isinstance(data, pd.DataFrame):
        return data.copy()
    if isinstance(data, (str, Path)):
        return pd.read_csv(str(data))
    raise ValueError("data must be a pandas.DataFrame or a path to CSV")


def _normalize_target_series(s: pd.Series) -> pd.Series:
    if s.dtype.kind in ("i", "u", "b"):
        return s.astype(int)

    s_num = pd.to_numeric(s, errors="coerce")
    if s_num.notna().all():
        return (s_num != 0).astype(int)

    s_str = s.astype(str).str.strip().str.lower()
    mapping = {
        "1": 1, "yes": 1, "true": 1, "ya": 1, "positif": 1,
        "0": 0, "no": 0, "false": 0, "tidak": 0, "negatif": 0
    }
    mapped = s_str.map(mapping)
    if mapped.notna().sum() >= int(0.6 * len(s)):
        return mapped.astype(int)

    raise ValueError("Target tidak bisa dinormalisasi")


# =========================================================
# TRAINING
# =========================================================
def train_and_save(
    data,
    test_size=DEFAULT_TEST_SIZE,
    random_state=DEFAULT_RANDOM_STATE,
    target=TARGET
):
    df = _read_input_data(data)

    missing = [c for c in ALL_FEATURES + [target] if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing columns: {missing}")

    X_raw = df[ALL_FEATURES].copy()
    y = _normalize_target_series(df[target])

    pre = Preprocessor()
    X = pre.fit_transform(X_raw)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if len(y.unique()) > 1 else None
    )

    base = DecisionTreeClassifier(
        max_depth=3,
        min_samples_leaf=10,
        class_weight="balanced",
        random_state=random_state
    )

    param_grid = {
        "max_depth": [3, 4, 5, None],
        "min_samples_split": [2, 5, 10],
        "criterion": ["gini", "entropy"]
    }

    gs = GridSearchCV(
        base,
        param_grid,
        cv=5,
        scoring="accuracy",
        n_jobs=-1
    )
    gs.fit(X_train, y_train)

    best = gs.best_estimator_

    # ===============================
    # Evaluation
    # ===============================
    y_pred = best.predict(X_test)
    proba = best.predict_proba(X_test)[:, 1]  # type: ignore

    acc = float(accuracy_score(y_test, y_pred))
    auc = float(roc_auc_score(y_test, proba))
    cm = confusion_matrix(y_test, y_pred).tolist()

    # ===============================
    # SAVE MODEL
    # ===============================
    _ensure_model_dirs()

    bundle = {
        "model": best,
        "preprocessor": pre
    }

    joblib.dump(bundle, MODEL_BUNDLE_PATH)

    # ===============================
    # META
    # ===============================
    fi = best.feature_importances_
    fi_map = {
        feat: float(round(v, 6))
        for feat, v in zip(ALL_FEATURES, fi)
    }

    meta = {
        "model_name": best.__class__.__name__,
        "algorithm": "Decision Tree",
        "features": ALL_FEATURES,
        "target": target,
        "test_accuracy": acc,
        "roc_auc": auc,
        "confusion_matrix": cm,
        "best_params": gs.best_params_,
        "trained_at": datetime.utcnow().isoformat() + "Z",
        "model_path": str(Path(MODEL_BUNDLE_PATH).resolve()),
        "feature_importances": fi_map
    }

    with open(MODEL_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return meta


# =========================================================
# LOAD MODEL
# =========================================================
def load_bundle():
    if not os.path.exists(MODEL_BUNDLE_PATH):
        raise FileNotFoundError("Model belum dilatih")

    return joblib.load(MODEL_BUNDLE_PATH)


# =========================================================
# PREDICT
# =========================================================
def predict_single(payload: dict):
    bundle = load_bundle()

    model = bundle["model"]
    pre = bundle["preprocessor"]

    payload_norm = {f: payload.get(f, np.nan) for f in ALL_FEATURES}
    X = pd.DataFrame([payload_norm], columns=ALL_FEATURES)

    X_proc = pre.transform(X)

    pred = int(model.predict(X_proc)[0])
    proba = float(model.predict_proba(X_proc)[0][1])  # type: ignore

    return {
        "prediction": pred,
        "label": "Diabetes Mellitus" if pred == 1 else "Non-Diabetes Mellitus",
        "probability": proba,
        "probability_pct": round(proba * 100, 2)
    }


# =========================================================
# CLI TRAIN
# =========================================================
if __name__ == "__main__":
    df = pd.read_csv(DIABETES_CSV)
    meta = train_and_save(df)
    print(json.dumps(meta, indent=2))
