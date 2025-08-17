import React, { useState } from "react";
import UploadPanel from "./components/UploadPanel";
import KPICards from "./components/KPICards";
import FilterPanel from "./components/FilterPanel";
import ChartsGrid from "./components/ChartsGrid";
import Chatbot from "./components/Chatbot";
import { getData } from "./services/api";

export default function App(){
  const [session, setSession] = useState(null);
  const [meta, setMeta] = useState(null); // profile, kpis, charts
  const [rows, setRows] = useState([]);
  const [filters, setFilters] = useState({});
  const onUploadSuccess = (sessionId, payload) => {
    setSession(sessionId)
    setMeta(payload)
    // load first batch of rows
    getData(sessionId, 500).then(r => setRows(r.rows))
  }
  return (
    <div className="min-h-screen bg-gray-100">
      <div className="max-w-7xl mx-auto p-6">
        <header className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-extrabold">AutoDash — PowerBI-style</h1>
          <UploadPanel onSuccess={onUploadSuccess}/>
        </header>

        <div className="grid grid-cols-12 gap-6">
          {/* Left: Filters */}
          <aside className="col-span-3 bg-white p-4 rounded-lg shadow">
            <FilterPanel meta={meta} rows={rows} onFilterChange={setFilters}/>
          </aside>

          {/* Main: KPIs + Charts */}
          <main className="col-span-6">
            <div className="mb-4">
              <KPICards kpis={meta?.kpis}/>
            </div>
            <ChartsGrid sessionId={session} charts={meta?.charts} rows={rows} filters={filters}/>
          </main>

          {/* Right: Chat */}
          <aside className="col-span-3 bg-white p-4 rounded-lg shadow">
            <Chatbot sessionId={session}/>
          </aside>
        </div>
      </div>
    </div>
  )
}
