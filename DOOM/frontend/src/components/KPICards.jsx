import React from "react";

export default function KPICards({kpis}){
  if(!kpis) return <div>Upload a file to see KPIs</div>
  const entries = Object.entries(kpis)
  return (
    <div className="grid grid-cols-4 gap-4">
      {entries.slice(0,4).map(([k,v]) => (
        <div key={k} className="kpi-card">
          <div className="kpi-title">{k}</div>
          <div className="kpi-value">{v}</div>
        </div>
      ))}
    </div>
  )
}
