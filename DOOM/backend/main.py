# backend/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from io import BytesIO
from typing import Dict, Any
from dotenv import load_dotenv
import os

load_dotenv()

from utils.cleaning import auto_clean
from utils.eda import profile_dataframe, detect_outliers_iqr
from utils.charts import suggest_charts
from utils.kpis import compute_domain_kpis
from utils.pinecone_client import upsert_dataframe, query as pinecone_query
from groq_client import ask_groq

app = FastAPI(title="AutoDash Backend")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

SESSIONS = {}  # session_id -> dataframe (in-memory for simplicity). For production, persist to S3/db.

def read_bytes_to_df(data: bytes, filename: str) -> pd.DataFrame:
    if filename.lower().endswith(".csv"):
        return pd.read_csv(BytesIO(data))
    else:
        return pd.read_excel(BytesIO(data))

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    try:
        df = read_bytes_to_df(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {e}")
    df_clean = auto_clean(df)
    # session id = filename + timestamp (simple)
    sid = f"{file.filename}_{len(SESSIONS)+1}"
    SESSIONS[sid] = df_clean
    # upsert into Pinecone (sampled inside function)
    upsert_dataframe(df_clean, namespace=sid)
    # prepare profile, kpis, charts
    profile = profile_dataframe(df_clean)
    outliers = detect_outliers_iqr(df_clean)
    charts = suggest_charts(df_clean, limit=6)
    kpis = compute_domain_kpis(df_clean)
    return {"session_id": sid, "rows": int(df_clean.shape[0]), "cols": int(df_clean.shape[1]),
            "profile": profile, "outliers": outliers, "charts": charts, "kpis": kpis}

@app.get("/data")
def get_data(session_id: str, limit: int = 1000):
    df = SESSIONS.get(session_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Invalid session")
    # return first `limit` rows as JSON
    return {"rows": df.head(limit).to_dict(orient="records")}

@app.get("/drill")
def drill(session_id: str, column: str, value: str, limit: int = 1000):
    df = SESSIONS.get(session_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Invalid session")
    # treat numeric values too
    try:
        # try convert to numeric
        val = float(value)
        df_f = df[df[column].astype(float) == val]
    except Exception:
        df_f = df[df[column].astype(str) == value]
    return {"rows": df_f.head(limit).to_dict(orient="records"), "count": int(df_f.shape[0])}

@app.post("/chat")
async def chat(session_id: str, question: str):
    df = SESSIONS.get(session_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Invalid session")
    # 1) retrieve top rows from pinecone namespace for this session
    matches = pinecone_query(question, top_k=5, namespace=session_id)
    # build context text from matches
    contexts = []
    for m in matches:
        meta = m.get("metadata", {})
        contexts.append(meta.get("text", ""))
    # 2) craft prompt: brief instruction + contexts + user question
    prompt = "You are a concise data assistant. Answer briefly (1-3 sentences) and then show the most relevant rows. Context rows:\n\n"
    for i,c in enumerate(contexts):
        prompt += f"Row {i+1}: {c}\n"
    prompt += f"\nUser question: {question}\n\nProvide a short answer followed by 'Relevant rows:' and then list the row texts.\n"
    # 3) call GROQ LLM
    try:
        reply = ask_groq(prompt, max_tokens=256, temperature=0.0)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GROQ call failed: {e}")
    return {"answer": reply, "contexts": contexts}
