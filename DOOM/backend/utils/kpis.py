# backend/utils/kpis.py
from __future__ import annotations
import pandas as pd
from typing import Dict

def find_cols_by_tokens(cols, tokens):
    lc = [c.lower() for c in cols]
    for tok in tokens:
        for i,c in enumerate(lc):
            if tok in c:
                return cols[i]
    return None

def compute_domain_kpis(df: pd.DataFrame) -> Dict[str,str]:
    cols = list(df.columns)
    revenue_col = find_cols_by_tokens(cols, ["revenue","sale","amount","price","total"])
    orders_col = find_cols_by_tokens(cols, ["order_id","order","orders","transactions","qty","quantity"])
    customer_col = find_cols_by_tokens(cols, ["customer","client","user","buyer","email","account"])
    sessions_col = find_cols_by_tokens(cols, ["session","visits","visitors"])
    conversions_col = find_cols_by_tokens(cols, ["conversion","conversions","converted","purchase"])
    kpis = {"Rows": str(len(df)), "Columns": str(len(df.columns))}
    def is_num(c): return c is not None and pd.api.types.is_numeric_dtype(df[c])
    if revenue_col and is_num(revenue_col):
        total_rev = float(df[revenue_col].sum())
        kpis["Total Revenue"] = f"{total_rev:,.2f}"
        if orders_col and is_num(orders_col):
            tot_ord = float(df[orders_col].sum())
            if tot_ord > 0:
                kpis["AOV"] = f"{(total_rev/tot_ord):.2f}"
        else:
            kpis["AOV (row)"] = f"{(total_rev/len(df)):.2f}"
    if orders_col:
        if is_num(orders_col):
            kpis["Total Orders"] = str(int(df[orders_col].sum()))
        else:
            kpis["Total Orders (unique)"] = str(int(df[orders_col].nunique(dropna=True)))
    else:
        kpis["Total Orders (rows)"] = str(len(df))
    if customer_col:
        kpis["Unique Customers"] = str(int(df[customer_col].nunique(dropna=True)))
    if sessions_col and (conversions_col or orders_col):
        visits = float(df[sessions_col].sum()) if is_num(sessions_col) else float(len(df))
        convs = 0.0
        if conversions_col and is_num(conversions_col):
            convs = float(df[conversions_col].sum())
        elif orders_col and is_num(orders_col):
            convs = float(df[orders_col].sum())
        else:
            convs = float(len(df))
        if visits > 0:
            kpis["Conversion Rate"] = f"{(convs/visits*100):.2f}%"
    # growth (month-over-month)
    date_col = find_cols_by_tokens(cols, ["date","order_date","timestamp","time"])
    if date_col:
        try:
            dser = pd.to_datetime(df[date_col], errors="coerce")
            if dser.notna().sum() > 0:
                df2 = df.copy(); df2[date_col] = dser; df2 = df2.dropna(subset=[date_col])
                df2["__mon"] = df2[date_col].dt.to_period("M")
                if revenue_col and is_num(revenue_col):
                    monthly = df2.groupby("__mon")[revenue_col].sum().sort_index()
                    if len(monthly) >= 2:
                        prev = monthly.iloc[-2]; cur = monthly.iloc[-1]
                        if prev != 0:
                            kpis["MoM Revenue Growth"] = f"{((cur-prev)/abs(prev)*100):.2f}%"
                else:
                    monthly = df2.groupby("__mon").size().sort_index()
                    if len(monthly) >= 2:
                        prev = monthly.iloc[-2]; cur = monthly.iloc[-1]
                        if prev != 0:
                            kpis["MoM Row Growth"] = f"{((cur-prev)/abs(prev)*100):.2f}%"
        except Exception:
            pass
    return kpis
