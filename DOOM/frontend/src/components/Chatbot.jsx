import React, { useState } from "react";
import { chat } from "../services/api";

export default function Chatbot({ sessionId }){
  const [q, setQ] = useState("");
  const [resp, setResp] = useState(null);
  const [loading, setLoading] = useState(false);

  const ask = async () => {
    if(!sessionId) return alert("Upload dataset first");
    setLoading(true)
    try{
      const r = await chat(sessionId, q);
      setResp(r)
    }catch(e){ console.error(e); alert("Chat error: " + e?.response?.data?.detail || e.message) }
    finally{ setLoading(false) }
  }

  return (
    <div>
      <h3 className="font-semibold mb-2">Data Chat</h3>
      <textarea className="w-full border p-2 mb-2" rows={3} value={q} onChange={(e)=> setQ(e.target.value)} placeholder="Ask e.g., 'Top 5 customers by revenue'"/>
      <button onClick={ask} disabled={loading} className="px-4 py-2 bg-indigo-600 text-white rounded">{loading? 'Thinking...' : 'Ask'}</button>
      <div className="mt-4 bg-gray-50 p-3 rounded">
        {resp ? (
          <>
            <div className="mb-2"><strong>Answer:</strong></div>
            <div className="whitespace-pre-wrap">{resp.answer}</div>
            <div className="mt-3 text-sm text-gray-600"><strong>Contexts:</strong></div>
            <ul className="list-disc ml-6">
              {resp.contexts?.map((c,i)=> <li key={i}><pre className="whitespace-pre-wrap">{c}</pre></li>)}
            </ul>
          </>
        ) : <div className="text-sm text-gray-500">No answer yet</div>}
      </div>
    </div>
  )
}
