import React, { useEffect, useState, useCallback } from 'react'
import { Search, ArrowUpDown, ChevronLeft, ChevronRight } from 'lucide-react'
import { fetchData } from '../api/client'
import { FilterBar } from '../components/FilterBar'
import { Badge, LoadingState, ErrorState } from '../components/Badge'

const DISPLAY_COLUMNS = [
  { key: 'date', label: 'Date' },
  { key: 'day_name', label: 'Day' },
  { key: 'waste_category', label: 'Category' },
  { key: 'food_waste_kg', label: 'Waste (kg)' },
  { key: 'meals_served', label: 'Meals Served' },
  { key: 'waste_per_meal_kg', label: 'kg / Meal' },
  { key: 'kitchen_staff', label: 'Staff' },
  { key: 'staff_experience', label: 'Experience' },
  { key: 'temperature_C', label: 'Temp (°C)' },
  { key: 'humidity_percent', label: 'Humidity (%)' },
  { key: 'special_event', label: 'Event' },
  { key: 'is_high_volume_outlier', label: 'Flags' },
]

export default function ExploreData({ filterOptions, filters, onChangeFilters, onResetFilters }) {
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState('date')
  const [sortDir, setSortDir] = useState('desc')
  const [page, setPage] = useState(1)
  const pageSize = 20

  const [payload, setPayload] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Debounce search input slightly
  useEffect(() => {
    const t = setTimeout(() => {
      setSearch(searchInput.trim())
      setPage(1)
    }, 250)
    return () => clearTimeout(t)
  }, [searchInput])

  const loadRows = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetchData(filters, {
        search,
        sort_by: sortBy,
        sort_dir: sortDir,
        page,
        page_size: pageSize,
      })
      setPayload(res)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [filters, search, sortBy, sortDir, page])

  useEffect(() => {
    loadRows()
  }, [loadRows])

  const handleSort = (colKey) => {
    if (colKey === 'is_high_volume_outlier') return
    if (sortBy === colKey) {
      setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
    } else {
      setSortBy(colKey)
      setSortDir('desc')
    }
    setPage(1)
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Explore Cleaned Records</h1>
          <p>Search, filter, sort, and inspect individual daily cafeteria service records.</p>
        </div>
        <Badge type="measured">Measured Data</Badge>
      </div>

      <FilterBar
        options={filterOptions}
        filters={filters}
        onChange={(next) => {
          setPage(1)
          onChangeFilters(next)
        }}
        onReset={() => {
          setSearchInput('')
          setPage(1)
          onResetFilters()
        }}
      />

      <div className="card">
        <div className="table-toolbar">
          <div className="search-wrap">
            <Search size={16} />
            <input
              type="text"
              className="search-input"
              placeholder="Search date, category, day, or experience..."
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
          </div>
          <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            {payload ? `${payload.total_rows.toLocaleString()} matching records` : ''}
          </span>
        </div>

        {loading && <LoadingState message="Querying filtered records..." />}
        {!loading && error && <ErrorState message={error} onRetry={loadRows} />}

        {!loading && !error && payload && (
          <>
            <div className="table-scroll">
              <table className="data-table">
                <thead>
                  <tr>
                    {DISPLAY_COLUMNS.map((col) => (
                      <th key={col.key} onClick={() => handleSort(col.key)}>
                        {col.label}{' '}
                        {col.key !== 'is_high_volume_outlier' && (
                          <ArrowUpDown
                            size={12}
                            style={{
                              opacity: sortBy === col.key ? 1 : 0.35,
                              verticalAlign: 'middle',
                            }}
                          />
                        )}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {(payload.rows || []).length === 0 ? (
                    <tr>
                      <td colSpan={DISPLAY_COLUMNS.length} style={{ textAlign: 'center', padding: 24 }}>
                        No records match your current filters or search.
                      </td>
                    </tr>
                  ) : (
                    payload.rows.map((row, i) => (
                      <tr key={`${row.date}-${i}`}>
                        <td>{row.date}</td>
                        <td>{row.day_name}</td>
                        <td>{row.waste_category}</td>
                        <td>
                          <strong>{Number(row.food_waste_kg).toFixed(2)}</strong>
                        </td>
                        <td>{Number(row.meals_served).toLocaleString()}</td>
                        <td>{Number(row.waste_per_meal_kg).toFixed(3)}</td>
                        <td>{row.kitchen_staff}</td>
                        <td>{row.staff_experience}</td>
                        <td>
                          {row.temperature_C === null || row.temperature_C === undefined ? (
                            <span style={{ color: 'var(--text-muted)' }}>NaN</span>
                          ) : (
                            Number(row.temperature_C).toFixed(1)
                          )}
                        </td>
                        <td>{Number(row.humidity_percent).toFixed(1)}</td>
                        <td>{row.special_event ? 'Yes' : 'No'}</td>
                        <td>
                          {row.is_high_volume_outlier === 1 && (
                            <Badge type="warning">&gt;500 meals</Badge>
                          )}{' '}
                          {row.is_temp_anomaly === 1 && (
                            <Badge type="estimate">Temp anomaly</Badge>
                          )}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>

            <div className="pagination">
              <span>
                Page {payload.page} of {Math.max(1, payload.total_pages)}
              </span>
              <div className="pagination-btns">
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                >
                  <ChevronLeft size={14} /> Prev
                </button>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  disabled={page >= (payload.total_pages || 1)}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next <ChevronRight size={14} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
