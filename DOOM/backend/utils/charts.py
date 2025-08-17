# backend/utils/charts.py
from __future__ import annotations
import pandas as pd
from typing import List, Dict

def first_numeric(df: pd.DataFrame):
    return next((c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])), None)

def first_datetime(df: pd.DataFrame):
    return next((c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])), None)

def first_categorical(df: pd.DataFrame):
    return next((c for c in df.columns if df[c].dtype == 'object' or pd.api.types.is_categorical_dtype(df[c])), None)

def suggest_charts(df: pd.DataFrame, limit: int = 5) -> List[Dict]:
    specs = []
    num = first_numeric(df)
    dt = first_datetime(df)
    cat = first_categorical(df)
    if dt and num:
        specs.append({"type":"line","x":dt,"y":num,"title":f"{num} over time"})
    if cat and num:
        specs.append({"type":"bar","x":cat,"y":num,"agg":"sum","title":f"{num} by {cat}"})
    if num:
        specs.append({"type":"hist","x":num,"nbins":30,"title":f"Distribution of {num}"})
    if num:
        # scatter if we have second numeric
        nums = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        if len(nums) >= 2:
            specs.append({"type":"scatter","x":nums[0],"y":nums[1],"title":f"{nums[0]} vs {nums[1]}"})
    return specs[:limit]
