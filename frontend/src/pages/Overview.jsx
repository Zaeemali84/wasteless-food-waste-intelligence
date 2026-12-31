import React, { useEffect, useState, useCallback } from 'react'
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
} from 'recharts'
import { Scale, Activity, CalendarRange, Database, Info } from 'lucide-react'
import { fetchSummary, fetchEda } from '../api/client'
import { KpiCard } from '../components/KpiCard'
import { FilterBar } from '../components/FilterBar'
import { Badge, LoadingState, ErrorState } from '../components/Badge'

const CAT_COLORS = ['#1b7a57', '#2f9e73', '#d97706', '#2563eb']

export default function Overview({ filterOptions, filters, onChangeFilters, onResetFilters }) {
  const [summary, setSummary] = useState(null)
  const [eda, setEda] = useState(null)
  const [trendMode, setTrendMode] = useState('weekly')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [s, e] = await Promise.all([fetchSummary(filters), fetchEda(filters)])
      setSummary(s)
      setEda(e)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    loadData()
  }, [loadData])

  const trendData =
    trendMode === 'daily'
      ? (eda?.daily_trend || []).map((d) => ({
          label: d.date,
          value: d.food_waste_kg,
          extra: `${d.meals_served} meals`,
        }))
      : trendMode === 'monthly'
        ? (eda?.monthly_trend || []).map((d) => ({
            label: d.year_month,
            value: d.total_waste_kg,
            extra: `avg ${d.avg_waste_kg} kg`,
          }))
        : (eda?.weekly_trend || []).map((d) => ({
            label: d.week_start,
            value: d.total_waste_kg,
            extra: `${d.record_count} days`,
          }))

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Cafeteria Food Waste Overview</h1>
          <p>
            Live KPIs, trends, and category comparisons computed directly from the cleaned Kaggle
            dataset via FastAPI.
          </p>
        </div>
        <Badge type="measured">All figures measured from dataset</Badge>
      </div>

      <FilterBar
        options={filterOptions}
        filters={filters}
        onChange={onChangeFilters}
        onReset={onResetFilters}
      />

      {loading && <LoadingState />}
      {!loading && error && <ErrorState message={error} onRetry={loadData} />}

      {!loading && !error && summary && eda && (
        <>
          <div className="kpi-grid">
            <KpiCard
              title="Total Measured Waste"
              value={`${Number(summary.total_waste_kg).toLocaleString()} kg`}
              subtitle={`Across ${Number(summary.total_meals_served).toLocaleString()} meals served`}
              icon={Scale}
              badgeType="measured"
            />
            <KpiCard
              title="Average Waste / Record"
              value={`${summary.avg_waste_kg} kg`}
              subtitle={`Median: ${summary.median_waste_kg} kg · Max: ${summary.max_waste_kg} kg`}
              icon={Activity}
              badgeType="measured"
            />
            <KpiCard
              title="Filtered Record Count"
              value={Number(summary.record_count).toLocaleString()}
              subtitle={`${summary.special_event_days} special events · ${summary.high_volume_outlier_days} high-vol outliers`}
              icon={Database}
              badgeType="measured"
            />
            <KpiCard
              title="Date Coverage"
              value={`${summary.date_min} → ${summary.date_max}`}
              subtitle={`Avg proxy: ${summary.avg_waste_per_meal_kg ?? '—'} kg/meal`}
              icon={CalendarRange}
              badgeType="measured"
            />
          </div>

          {summary.waste_pct_note && (
            <div className="notice-banner">
              <Info size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <span>
                <strong>Dataset note:</strong> {summary.waste_pct_note}
              </span>
            </div>
          )}

          <div className="chart-grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Food Waste Trend (kg)</h2>
                  <p>Toggle between daily, weekly, and monthly aggregates.</p>
                </div>
                <div className="segmented" role="tablist" aria-label="Trend granularity">
                  {['daily', 'weekly', 'monthly'].map((mode) => (
                    <button
                      key={mode}
                      type="button"
                      className={trendMode === mode ? 'active' : ''}
                      onClick={() => setTrendMode(mode)}
                    >
                      {mode.charAt(0).toUpperCase() + mode.slice(1)}
                    </button>
                  ))}
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={trendData} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis dataKey="label" tick={{ fontSize: 11 }} minTickGap={28} />
                    <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                    <Tooltip
                      formatter={(val) => [`${Number(val).toLocaleString()} kg`, 'Waste']}
                    />
                    <Area
                      type="monotone"
                      dataKey="value"
                      stroke="#1b7a57"
                      fill="#1b7a57"
                      fillOpacity={0.18}
                      strokeWidth={2}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Waste by Category</h2>
                  <p>Total measured food waste (kg) across standardized categories.</p>
                </div>
                <Badge type="measured">Measured Data</Badge>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={eda.by_category || []}
                    margin={{ top: 8, right: 12, left: 0, bottom: 0 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                    <Tooltip
                      formatter={(val, name) => [
                        `${Number(val).toLocaleString()} kg`,
                        name === 'total_waste_kg' ? 'Total Waste' : 'Avg Waste',
                      ]}
                    />
                    <Bar dataKey="total_waste_kg" radius={[6, 6, 0, 0]}>
                      {(eda.by_category || []).map((entry, idx) => (
                        <Cell key={entry.category} fill={CAT_COLORS[idx % CAT_COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h2>Key Evidence-Based Observations</h2>
                <p>Separating measured observations from operational waste-reduction actions.</p>
              </div>
              <Badge type="recommendation">Insights & Actions</Badge>
            </div>
            <div className="insights-list">
              {(eda.by_category || []).length > 0 && (
                <div className="insight-item">
                  <strong>Top Waste Category (Measured)</strong>
                  {[...(eda.by_category || [])].sort(
                    (a, b) => b.total_waste_kg - a.total_waste_kg
                  )[0].category}{' '}
                  leads filtered total waste at{' '}
                  {Number(
                    [...(eda.by_category || [])].sort(
                      (a, b) => b.total_waste_kg - a.total_waste_kg
                    )[0].total_waste_kg
                  ).toLocaleString()}{' '}
                  kg.
                </div>
              )}
              {(eda.by_special_event || []).length === 2 && (
                <div className="insight-item">
                  <strong>Special Event Comparison (Measured)</strong>
                  {eda.by_special_event.map((ev) => (
                    <div key={ev.special_event}>
                      {ev.label}: avg <b>{ev.avg_waste_kg} kg</b> ({ev.record_count} days)
                    </div>
                  ))}
                </div>
              )}
              <div className="insight-item">
                <strong>Practical Action (Recommendation)</strong>
                Prioritize pre-service portion forecasting on high-volume days and special events.
                Use the AI Assistant page for cited USDA/FDA/EPA storage & waste-reduction guidance.
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
