import React, { useEffect, useState } from "react";

export default function FilterPanel({ meta, rows, onFilterChange }){
  // Build simple filters from meta.profile.columns (if available)
  const [selectedFilters, setSelectedFilters] = useState({});

  useEffect(()=> {
    onFilterChange(selectedFilters)
  }, [selectedFilters])

  if(!meta) return <div>No dataset loaded. Upload to see filters.</div>

  // display first 4 columns as sample filter controls
  const cols = meta.profile?.columns?.slice(0,4) || []
  return (
    <div>
      <h3 className="text-lg font-semibold mb-2">Filters</h3>
      {cols.map(col => (
        <div key={col.name} className="mb-3">
          <label className="block text-sm font-medium">{col.name}</label>
          {/* simple text input for demo — production: render based on dtype */}
          <input className="mt-1 block w-full border rounded p-2" placeholder={`Filter ${col.name}`}
            onChange={(e)=> setSelectedFilters(s => ({...s, [col.name]: e.target.value}))}/>
        </div>
      ))}
    </div>
  )
}
