import React from "react";
import Plot from "react-plotly.js";
import { drill } from "../services/api";

export default function ChartsGrid({ sessionId, charts, rows, filters }){
  if(!charts) return <div>No charts suggested yet.</div>

  const handlePointClick = async (data, chartSpec) => {
    if(!sessionId) return;
    const point = data.points[0];
    // identify x field and x value
    const xVal = point.x || point.label;
    const xField = chartSpec.x;
    // call backend drill
    const res = await drill(sessionId, xField, String(xVal));
    // for demo, open results in new tab or console
    console.log("Drill results", res);
    alert(`Drill: ${res.count} rows — open console to inspect`);
  }

  return (
    <div className="grid grid-cols-2 gap-4">
      {charts.map((spec, idx) => {
        // derive data for plot from rows
        // naive build: for bar sum by category, etc. Assume backend also returned data in advanced build.
        // For MVP, we build charts from `rows` client side.
        const layout = {title: spec.title, autosize:true}
        let data = []
        try {
          if(spec.type === "line"){
            data = [{ x: rows.map(r=> r[spec.x]), y: rows.map(r=> r[spec.y]), type: 'scatter', mode:'lines+markers' }]
          } else if(spec.type === "bar" && spec.agg === "sum"){
            // aggregate
            const agg = {};
            rows.forEach(r => { const k = r[spec.x] || "Unknown"; agg[k] = (agg[k]||0) + (Number(r[spec.y])||0) })
            const xs = Object.keys(agg); const ys = xs.map(k=> agg[k])
            data = [{ x: xs, y: ys, type:'bar' }]
          } else if(spec.type === "hist"){
            data = [{ x: rows.map(r=> r[spec.x]), type:'histogram' }]
          } else if(spec.type === "scatter"){
            data = [{ x: rows.map(r=> r[spec.x]), y: rows.map(r=> r[spec.y]), mode:'markers', type:'scatter' }]
          } else {
            data = [{ x: rows.map((r,i)=> i), y: rows.map(r=> Object.values(r)[0]), type:'bar' }]
          }
        } catch(e){
          data = []
        }
        return (
          <div key={idx} className="bg-white p-4 rounded shadow">
            <Plot
              data={data}
              layout={layout}
              style={{width: '100%', height: '320px'}}
              onClick={(d)=> handlePointClick(d, spec)}
            />
          </div>
        )
      })}
    </div>
  )
}
