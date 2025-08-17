# backend/utils/eda.py
from __future__ import annotations
import pandas as pd
import numpy as np
from typing import Dict

def profile_dataframe(df: pd.DataFrame) -> Dict:
    info = {"rows": int(df.shape[0]), "cols": int(df.shape[1]), "columns": []}
    for c in df.columns:
        s = df[c]
        entry = {"name": c, "dtype": str(s.dtype), "nulls": int(s.isna().sum()), "unique": int(s.nunique(dropna=True))}
        if pd.api.types.is_numeric_dtype(s):
            entry.update({
                "mean": float(np.nanmean(s)),
                "median": float(np.nanmedian(s)),
                "std": float(np.nanstd(s)),
                "min": float(np.nanmin(s)),
                "max": float(np.nanmax(s))
            })
        entry["sample"] = s.dropna().astype(str).head(3).tolist()
        info["columns"].append(entry)
    return info

def detect_outliers_iqr(df: pd.DataFrame, max_cols: int = 5) -> Dict:
    numerics = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    out = {}
    for c in numerics[:max_cols]:
        x = df[c].astype(float)
        q1, q3 = np.nanpercentile(x, 25), np.nanpercentile(x, 75)
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out[c] = int(((x < low) | (x > high)).sum())
    return out
