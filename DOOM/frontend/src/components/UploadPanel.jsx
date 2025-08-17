import React, { useRef, useState } from "react";
import { uploadFile } from "../services/api";

export default function UploadPanel({ onSuccess }){
  const fileRef = useRef();
  const [loading, setLoading] = useState(false);
  const handleUpload = async () => {
    const f = fileRef.current.files[0];
    if (!f) return alert("Select a file!");
    setLoading(true);
    try{
      const res = await uploadFile(f);
      onSuccess(res.session_id, {
        profile: res.profile,
        charts: res.charts,
        kpis: res.kpis,
        outliers: res.outliers
      });
      alert("Upload OK — session: " + res.session_id);
    }catch(e){
      console.error(e); alert("Upload failed: " + e?.response?.data?.detail || e.message);
    }finally{ setLoading(false) }
  }
  return (
    <div className="flex items-center gap-3">
      <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls" className="hidden" id="file-in"/>
      <label htmlFor="file-in" className="cursor-pointer inline-block px-4 py-2 bg-white border rounded">Choose File</label>
      <button onClick={handleUpload} disabled={loading} className="px-4 py-2 bg-indigo-600 text-white rounded">{loading? 'Uploading...' : 'Upload'}</button>
    </div>
  )
}
