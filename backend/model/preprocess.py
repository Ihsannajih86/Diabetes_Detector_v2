from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from typing import List, Optional

# ===============================
# FEATURES
# ===============================
NUMERIC_FEATURES: List[str] = [
    "age", "pulse_rate", "systolic_bp", "diastolic_bp",
    "glucose", "height", "weight", "bmi"
]

CATEGORICAL_FEATURES: List[str] = ["gender"]

BINARY_FEATURES: List[str] = [
    "family_diabetes", "hypertensive",
    "family_hypertension", "cardiovascular_disease", "stroke"
]

ALL_FEATURES: List[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES + BINARY_FEATURES
TARGET = "diabetic"

# ===============================
# NORMALIZER
# ===============================
def _normalize_bool_series(s: pd.Series) -> pd.Series:
    def map_val(v):
        if pd.isna(v):
            return np.nan
        sv = str(v).strip().lower()
        if sv in ("1", "true", "yes", "ya", "positif"):
            return 1
        if sv in ("0", "false", "no", "tidak", "negatif"):
            return 0
        try:
            iv = int(float(v))
            if iv in (0, 1):
                return iv
        except Exception:
            pass
        return np.nan
    return s.map(map_val)


def _encode_gender(s: pd.Series) -> pd.Series:
    def mg(v):
        if pd.isna(v):
            return np.nan
        sv = str(v).strip().lower()
        if sv in ("m", "male", "l", "laki", "laki-laki", "pria"):
            return 1
        if sv in ("f", "female", "p", "perempuan", "wanita"):
            return 0
        return np.nan
    return s.map(mg)


# ===============================
# PREPROCESSOR
# ===============================
class Preprocessor:
    def __init__(self, imputation_strategy: str = "median", scale: bool = True):
        self.imputer = SimpleImputer(strategy=imputation_strategy)
        self.scale = scale
        self.scaler: Optional[StandardScaler] = StandardScaler() if scale else None
        self.fitted: bool = False
        self.feature_order: List[str] = ALL_FEATURES.copy()

    def _prepare_df(self, df: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(df, pd.DataFrame):
            raise ValueError("Input must be a pandas DataFrame")

        df = df.copy()

        # pastikan semua kolom ada
        for c in ALL_FEATURES:
            if c not in df.columns:
                df[c] = np.nan

        # numeric coercion
        for n in NUMERIC_FEATURES:
            df[n] = pd.to_numeric(df[n], errors="coerce")

        # gender + binary
        df["gender"] = _encode_gender(df["gender"])
        for b in BINARY_FEATURES:
            df[b] = _normalize_bool_series(df[b])

        # ===============================
        # HEIGHT + BMI FIX (NO DOUBLE SCALE)
        # ===============================
        try:
            h = df["height"]
            w = df["weight"]

            # jika height > 3 → berarti cm → ubah ke meter
            h_m = h.where(h <= 3, h / 100.0)

            missing_bmi = df["bmi"].isna()
            bmi_calc = w / (h_m ** 2)

            df.loc[missing_bmi & bmi_calc.notna(), "bmi"] = bmi_calc
            df["height"] = h_m
        except Exception:
            pass

        return df[self.feature_order]

    def fit(self, df: pd.DataFrame) -> "Preprocessor":
        X = self._prepare_df(df)

        self.imputer.fit(X)

        # ===== FIX PYLANCE: CAST TO ndarray =====
        arr = np.asarray(self.imputer.transform(X))
        X_imp = pd.DataFrame(arr, columns=self.feature_order)

        if self.scale and self.scaler:
            self.scaler.fit(X_imp[NUMERIC_FEATURES])

        self.fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self.fitted:
            raise RuntimeError("Preprocessor must be fitted before transform().")

        X = self._prepare_df(df)

        # ===== FIX PYLANCE: CAST TO ndarray =====
        arr = np.asarray(self.imputer.transform(X))
        X_imp = pd.DataFrame(arr, columns=self.feature_order)

        if self.scale and self.scaler:
            scaled = np.asarray(self.scaler.transform(X_imp[NUMERIC_FEATURES]))
            X_imp.loc[:, NUMERIC_FEATURES] = scaled

        return X_imp.copy()

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.fit(df).transform(df)

    def get_feature_order(self) -> List[str]:
        return list(self.feature_order)
