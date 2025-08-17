# backend/utils/cleaning.py
from __future__ import annotations
import re
import pandas as pd

def normalize_strings(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.select_dtypes(include=["object"]).columns:
        out[col] = out[col].astype(str).str.strip()
    return out

def coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        s = out[col]
        # try datetime
        if s.dtype == object:
            try:
                parsed = pd.to_datetime(s, errors="coerce", infer_datetime_format=True)
                if parsed.notna().mean() > 0.5:
                    out[col] = parsed
                    continue
            except Exception:
                pass
        # try numeric
        try:
            num = pd.to_numeric(s, errors="coerce")
            if num.notna().sum() > 0:
                out[col] = num
        except Exception:
            pass
    return out

def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_numeric_dtype(out[col]):
            out[col] = out[col].fillna(out[col].median())
        else:
            mode = out[col].mode(dropna=True)
            out[col] = out[col].fillna(mode.iloc[0] if len(mode) else "Unknown")
    return out

def split_full_name(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if re.search(r"name", col, flags=re.I):
            if (out[col].astype(str).str.count(" ") >= 1).mean() > 0.7:
                parts = out[col].astype(str).str.split(" ", n=1, expand=True)
                out[f"{col}_first"] = parts[0]
                out[f"{col}_last"] = parts[1].fillna("")
    return out

def auto_clean(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_strings(df)
    df = coerce_types(df)
    df = handle_missing(df)
    df = split_full_name(df)
    df = df.drop_duplicates().reset_index(drop=True)
    return df
