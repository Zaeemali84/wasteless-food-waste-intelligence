import React, { useEffect, useState, useCallback } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
  ReferenceLine,
} from 'recharts'
import { fetchEda } from '../api/client'
import { FilterBar } from '../components/FilterBar'
import { Badge, LoadingState, ErrorState } from '../components/Badge'

export default function EdaInsights({ filterOptions, filters, onChangeFilters, onResetFilters }) {
  const [eda, setEda] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const loadEda = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      setEda(await fetchEda(filters))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    loadEda()
  }, [loadEda])

  const corrData = eda?.correlations
    ? (Array.isArray(eda.correlations)
        ? eda.correlations
        : Object.entries(eda.correlations).map(([feature, correlation]) => ({
            feature,
            correlation: Number(correlation),
          }))
      ).sort((a, b) => Math.abs(b.correlation) - Math.abs(a.correlation))
    : []

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>EDA & Analytical Insights</h1>
          <p>
            Interactive Recharts views complementing the 12 static Matplotlib/Seaborn charts in{' '}
            <code>notebooks/02_eda_and_insights.ipynb</code>.
          </p>
        </div>
        <Badge type="measured">Measured Data</Badge>
      </div>

      <FilterBar
        options={filterOptions}
        filters={filters}
        onChange={onChangeFilters}
        onReset={onResetFilters}
      />

      {loading && <LoadingState />}
      {!loading && error && <ErrorState message={error} onRetry={loadEda} />}

      {!loading && !error && eda && (
        <>
          <div className="chart-grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Average Waste by Day of Week</h2>
                  <p>Mean daily food_waste_kg across Monday–Sunday.</p>
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={eda.by_day_of_week || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis dataKey="day_name" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                    <Tooltip formatter={(v) => [`${v} kg`, 'Avg Waste']} />
                    <Bar dataKey="avg_waste_kg" fill="#1b7a57" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Special Event vs Regular Days</h2>
                  <p>Comparing average daily waste and waste per meal.</p>
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={eda.by_special_event || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                    <Tooltip formatter={(v) => [`${v} kg`, 'Avg Waste']} />
                    <Bar dataKey="avg_waste_kg" radius={[6, 6, 0, 0]}>
                      {(eda.by_special_event || []).map((entry) => (
                        <Cell
                          key={entry.special_event}
                          fill={entry.special_event === 1 ? '#d97706' : '#1b7a57'}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="chart-grid-2">
            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Average Waste by Staff Experience</h2>
                  <p>Includes explicit Unknown tag for 156 missing raw records.</p>
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={eda.by_staff_experience || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis dataKey="staff_experience" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                    <Tooltip formatter={(v) => [`${v} kg`, 'Avg Waste']} />
                    <Bar dataKey="avg_waste_kg" fill="#2563eb" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <div>
                  <h2>Correlation with food_waste_kg</h2>
                  <p>Pearson correlation coefficients on the filtered subset.</p>
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={corrData} layout="vertical" margin={{ left: 30, right: 16 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                    <XAxis type="number" domain={[-1, 1]} tick={{ fontSize: 11 }} />
                    <YAxis type="category" dataKey="feature" width={120} tick={{ fontSize: 11 }} />
                    <ReferenceLine x={0} stroke="#64748b" />
                    <Tooltip formatter={(v) => [Number(v).toFixed(3), 'Pearson r']} />
                    <Bar dataKey="correlation" radius={[0, 4, 4, 0]}>
                      {corrData.map((item) => (
                        <Cell
                          key={item.feature}
                          fill={item.correlation >= 0 ? '#1b7a57' : '#dc2626'}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="card" style={{ marginBottom: 18 }}>
            <div className="card-header">
              <div>
                <h2>Monthly Average Waste Trend</h2>
                <p>Tracks seasonal shifts and unusual high-volume months over time.</p>
              </div>
            </div>
            <div className="chart-container">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={eda.monthly_trend || []}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                  <XAxis dataKey="year_month" tick={{ fontSize: 11 }} minTickGap={16} />
                  <YAxis tick={{ fontSize: 11 }} unit=" kg" />
                  <Tooltip formatter={(v) => [`${v} kg`, 'Monthly Avg']} />
                  <Line
                    type="monotone"
                    dataKey="avg_waste_kg"
                    stroke="#1b7a57"
                    strokeWidth={2.5}
                    dot={{ r: 3 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h2>Data Quality & Statistical Caveats</h2>
                <p>Facts computed by backend analytics vs hypotheses to verify operationally.</p>
              </div>
            </div>
            <div className="insights-list">
              {eda.normal_volume_meals_correlation !== undefined && (
                <div className="insight-item">
                  <strong>Normal-Volume Correlation (Fact)</strong>
                  Excluding the 22 flagged high-volume rows (<code>meals_served &gt; 500</code>),
                  Pearson <i>r</i> between <code>meals_served</code> and <code>food_waste_kg</code>{' '}
                  is <strong>{Number(eda.normal_volume_meals_correlation).toFixed(3)}</strong>.
                </div>
              )}
              {(eda.notes || []).map((note, idx) => (
                <div key={idx} className="insight-item">
                  <strong>Analytical Note #{idx + 1}</strong>
                  {note}
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
