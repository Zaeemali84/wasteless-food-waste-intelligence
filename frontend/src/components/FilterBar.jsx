import React from 'react'
import { Filter, RotateCcw, Download } from 'lucide-react'
import { getReportDownloadUrl } from '../api/client'

export function FilterBar({ options, filters, onChange, onReset, showExport = true }) {
  const handle = (key) => (e) => onChange({ ...filters, [key]: e.target.value })

  return (
    <section className="filter-bar" aria-label="Dashboard filters">
      <div className="filter-bar-header">
        <div className="filter-label-title">
          <Filter size={16} />
          <span>Live Filters</span>
        </div>
        <div className="filter-actions">
          <button type="button" className="btn btn-ghost btn-sm" onClick={onReset}>
            <RotateCcw size={14} /> Reset
          </button>
          {showExport && (
            <>
              <a
                className="btn btn-secondary btn-sm"
                href={getReportDownloadUrl(filters, 'csv')}
                target="_blank"
                rel="noreferrer"
              >
                <Download size={14} /> CSV
              </a>
              <a
                className="btn btn-primary btn-sm"
                href={getReportDownloadUrl(filters, 'md')}
                target="_blank"
                rel="noreferrer"
              >
                <Download size={14} /> Waste Report
              </a>
            </>
          )}
        </div>
      </div>

      <div className="filter-grid">
        <label className="filter-field">
          <span>Start Date</span>
          <input
            type="date"
            value={filters.start_date || ''}
            min={options?.date_min}
            max={options?.date_max}
            onChange={handle('start_date')}
          />
        </label>

        <label className="filter-field">
          <span>End Date</span>
          <input
            type="date"
            value={filters.end_date || ''}
            min={options?.date_min}
            max={options?.date_max}
            onChange={handle('end_date')}
          />
        </label>

        <label className="filter-field">
          <span>Waste Category</span>
          <select value={filters.category || ''} onChange={handle('category')}>
            <option value="">All categories</option>
            {(options?.categories || []).map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </label>

        <label className="filter-field">
          <span>Day of Week</span>
          <select value={filters.day_of_week || ''} onChange={handle('day_of_week')}>
            <option value="">All days</option>
            {(options?.days || []).map((day) => (
              <option key={day} value={day}>
                {day}
              </option>
            ))}
          </select>
        </label>

        <label className="filter-field">
          <span>Special Event</span>
          <select value={filters.special_event ?? ''} onChange={handle('special_event')}>
            <option value="">All days</option>
            {(options?.special_events || []).map((ev) => (
              <option key={ev.value} value={String(ev.value)}>
                {ev.label}
              </option>
            ))}
          </select>
        </label>
      </div>
    </section>
  )
}
