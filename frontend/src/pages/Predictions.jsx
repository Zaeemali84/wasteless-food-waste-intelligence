import React, { useEffect, useState, useCallback } from 'react'
import {
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  BarChart,
  Bar,
  Cell,
} from 'recharts'
import { Calculator, AlertTriangle, CheckCircle2, Info } from 'lucide-react'
import { fetchModelInfo, postPredict } from '../api/client'
import { Badge, LoadingState, ErrorState } from '../components/Badge'

const DAY_OPTIONS = [
  { value: 0, label: 'Monday (0)' },
  { value: 1, label: 'Tuesday (1)' },
  { value: 2, label: 'Wednesday (2)' },
  { value: 3, label: 'Thursday (3)' },
  { value: 4, label: 'Friday (4)' },
  { value: 5, label: 'Saturday (5)' },
  { value: 6, label: 'Sunday (6)' },
]

export default function Predictions() {
  const [info, setInfo] = useState(null)
  const [form, setForm] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const [predicting, setPredicting] = useState(false)
  const [predError, setPredError] = useState(null)
  const [result, setResult] = useState(null)

  const loadInfo = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchModelInfo()
      setInfo(data)
      const ranges = data?.metadata?.numeric_ranges || {}
      const cats = data?.metadata?.categorical_values || {}
      setForm({
        meals_served: ranges.meals_served?.median ?? 250,
        kitchen_staff: ranges.kitchen_staff?.median ?? 12,
        temperature_C: ranges.temperature_C?.median ?? 22.0,
        humidity_percent: ranges.humidity_percent?.median ?? 60.0,
        day_of_week: ranges.day_of_week?.median ?? 2,
        special_event: 0,
        past_waste_kg: ranges.past_waste_kg?.median ?? 25.0,
        staff_experience: (cats.staff_experience || ['Intermediate'])[0] || 'Unknown',
      })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadInfo()
  }, [loadInfo])

  const handleField = (key, isNumber = false) => (e) => {
    const val = e.target.value
    setForm((prev) => ({
      ...prev,
      [key]: isNumber ? (val === '' ? '' : Number(val)) : val,
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setPredicting(true)
    setPredError(null)
    setResult(null)
    try {
      const payload = {
        meals_served: Number(form.meals_served),
        kitchen_staff: Number(form.kitchen_staff),
        temperature_C: form.temperature_C === '' ? null : Number(form.temperature_C),
        humidity_percent: Number(form.humidity_percent),
        day_of_week: Number(form.day_of_week),
        special_event: Number(form.special_event),
        past_waste_kg: Number(form.past_waste_kg),
        staff_experience: form.staff_experience,
      }
      const res = await postPredict(payload)
      setResult(res)
    } catch (err) {
      setPredError(err.message)
    } finally {
      setPredicting(false)
    }
  }

  if (loading) return <LoadingState message="Loading model metadata and evaluation metrics..." />
  if (error) return <ErrorState message={error} onRetry={loadInfo} />

  const metadata = info?.metadata || {}
  const metrics = info?.metrics || {}
  const baseline = metrics.baseline || {}
  const lrClipped = metrics.linear_regression_clipped || {}
  const sensitivity = metrics.error_summary?.volume_sensitivity || {}
  const scatterData = metrics.actual_vs_predicted_sample || []
  const coefs = metrics.model_coefficients_standardized || []
  const maxActual = scatterData.reduce((m, d) => Math.max(m, d.actual || 0, d.predicted || 0), 100)

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Food Waste Predictions</h1>
          <p>
            Scikit-learn Linear Regression estimator using strictly pre-service model inputs (
            <code>waste_category</code> excluded to prevent target leakage).
          </p>
        </div>
        <Badge type="estimate">Model Estimate</Badge>
      </div>

      <div className="chart-grid-2" style={{ alignItems: 'start' }}>
        <form className="card" onSubmit={handleSubmit}>
          <div className="card-header">
            <div>
              <h2>Prediction Inputs</h2>
              <p>Only features accepted by the trained pipeline are shown.</p>
            </div>
            <Calculator size={18} style={{ color: 'var(--primary)' }} />
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: 12,
              marginBottom: 16,
            }}
          >
            <label className="filter-field">
              <span>Meals Served (planned)</span>
              <input
                type="number"
                min={1}
                step={1}
                required
                value={form.meals_served}
                onChange={handleField('meals_served', true)}
              />
            </label>

            <label className="filter-field">
              <span>Kitchen Staff</span>
              <input
                type="number"
                min={1}
                step={1}
                required
                value={form.kitchen_staff}
                onChange={handleField('kitchen_staff', true)}
              />
            </label>

            <label className="filter-field">
              <span>Temperature (°C, optional)</span>
              <input
                type="number"
                step={0.1}
                placeholder="Leave blank to impute"
                value={form.temperature_C}
                onChange={handleField('temperature_C', true)}
              />
            </label>

            <label className="filter-field">
              <span>Humidity (%)</span>
              <input
                type="number"
                min={0}
                max={100}
                step={0.1}
                required
                value={form.humidity_percent}
                onChange={handleField('humidity_percent', true)}
              />
            </label>

            <label className="filter-field">
              <span>Day of Week</span>
              <select
                value={form.day_of_week}
                onChange={handleField('day_of_week', true)}
              >
                {DAY_OPTIONS.map((d) => (
                  <option key={d.value} value={d.value}>
                    {d.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="filter-field">
              <span>Special Event</span>
              <select
                value={form.special_event}
                onChange={handleField('special_event', true)}
              >
                <option value={0}>No (Regular Day)</option>
                <option value={1}>Yes (Special Event)</option>
              </select>
            </label>

            <label className="filter-field">
              <span>Past Waste (kg)</span>
              <input
                type="number"
                min={0}
                step={0.1}
                required
                value={form.past_waste_kg}
                onChange={handleField('past_waste_kg', true)}
              />
            </label>

            <label className="filter-field">
              <span>Staff Experience</span>
              <select
                value={form.staff_experience}
                onChange={handleField('staff_experience', false)}
              >
                {(metadata.categorical_values?.staff_experience || ['Beginner', 'Intermediate', 'Expert', 'Unknown']).map(
                  (opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  )
                )}
              </select>
            </label>
          </div>

          <button type="submit" className="btn btn-primary" disabled={predicting}>
            {predicting ? 'Estimating...' : 'Estimate Food Waste (kg)'}
          </button>

          {predError && (
            <div className="state-box state-error" style={{ marginTop: 14, padding: 14 }}>
              <strong>Prediction Error</strong>
              <p style={{ margin: 0 }}>{predError}</p>
            </div>
          )}
        </form>

        <div className="card">
          <div className="card-header">
            <div>
              <h2>Estimated Output</h2>
              <p>Clearly labeled as a model estimate, not measured waste.</p>
            </div>
            <Badge type="estimate">Model Estimate</Badge>
          </div>

          {!result ? (
            <div className="state-box" style={{ padding: 28 }}>
              <Info size={24} style={{ color: 'var(--text-muted)' }} />
              <p style={{ margin: 0, color: 'var(--text-muted)' }}>
                Submit the form to generate a predicted daily <code>food_waste_kg</code> estimate.
              </p>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div
                style={{
                  background: '#fffbeb',
                  border: '1px solid #fde68a',
                  borderRadius: 10,
                  padding: 18,
                  textAlign: 'center',
                }}
              >
                <div style={{ fontSize: '0.82rem', color: '#92400e', fontWeight: 600 }}>
                  Estimated Food Waste
                </div>
                <div style={{ fontSize: '2.2rem', fontWeight: 700, color: '#78350f' }}>
                  {Number(result.predicted_waste_kg).toFixed(2)} kg
                </div>
                <div style={{ fontSize: '0.78rem', color: '#92400e' }}>
                  Raw output: {Number(result.raw_prediction_kg).toFixed(2)} kg
                  {result.was_clipped ? ' (clipped to 0.0 kg)' : ''}
                </div>
              </div>

              {result.warning && (
                <div className="notice-banner" style={{ marginBottom: 0, background: '#fef2f2', borderColor: '#fecaca', color: '#991b1b' }}>
                  <AlertTriangle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
                  <span>{result.warning}</span>
                </div>
              )}

              <div className="insight-item" style={{ display: 'flex', gap: 8, alignItems: 'flex-start' }}>
                <CheckCircle2 size={16} style={{ color: 'var(--primary)', flexShrink: 0, marginTop: 2 }} />
                <span>{result.disclaimer}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="card" style={{ marginBottom: 18 }}>
        <div className="card-header">
          <div>
            <h2>Chronological Holdout Evaluation</h2>
            <p>
              Split: <code>{metadata.split_strategy}</code> · Train: {metrics.train_size} rows ·
              Test: {metrics.test_size} rows ({(metrics.test_date_range || []).join(' → ')})
            </p>
          </div>
          <Badge type="estimate">Model Evaluation</Badge>
        </div>

        <div className="kpi-grid" style={{ marginBottom: 0 }}>
          <div className="insight-item">
            <strong>Naive Baseline (train mean)</strong>
            MAE: <b>{baseline.mae}</b> kg · RMSE: <b>{baseline.rmse}</b> kg · R²:{' '}
            <b>{baseline.r2}</b>
          </div>
          <div className="insight-item">
            <strong>Linear Regression (clipped ≥ 0)</strong>
            MAE: <b>{lrClipped.mae}</b> kg · RMSE: <b>{lrClipped.rmse}</b> kg · R²:{' '}
            <b>{lrClipped.r2}</b>
          </div>
          {sensitivity.normal_volume_metrics && (
            <div className="insight-item">
              <strong>Normal Volume (≤500 meals, n={sensitivity.normal_volume_count})</strong>
              MAE: <b>{sensitivity.normal_volume_metrics.mae}</b> kg · RMSE:{' '}
              <b>{sensitivity.normal_volume_metrics.rmse}</b> kg · R²:{' '}
              <b>{sensitivity.normal_volume_metrics.r2}</b>
            </div>
          )}
          {sensitivity.high_volume_metrics && (
            <div className="insight-item">
              <strong>High-Volume Outliers (&gt;500 meals, n={sensitivity.high_volume_count})</strong>
              MAE: <b>{sensitivity.high_volume_metrics.mae}</b> kg · RMSE:{' '}
              <b>{sensitivity.high_volume_metrics.rmse}</b> kg · R²:{' '}
              <b>{sensitivity.high_volume_metrics.r2}</b>
            </div>
          )}
        </div>
      </div>

      <div className="chart-grid-2">
        <div className="card">
          <div className="card-header">
            <div>
              <h2>Actual vs Predicted (Test Holdout)</h2>
              <p>Points near the diagonal indicate closer estimates.</p>
            </div>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 16, left: 0, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                <XAxis type="number" dataKey="actual" name="Actual" unit=" kg" domain={[0, Math.ceil(maxActual)]} />
                <YAxis type="number" dataKey="predicted" name="Predicted" unit=" kg" domain={[0, Math.ceil(maxActual)]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                <ReferenceLine
                  segment={[{ x: 0, y: 0 }, { x: Math.ceil(maxActual), y: Math.ceil(maxActual) }]}
                  stroke="#dc2626"
                  strokeDasharray="4 4"
                />
                <Scatter name="Test Records" data={scatterData} fill="#1b7a57" fillOpacity={0.7} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h2>Standardized Feature Coefficients</h2>
              <p>Relative influence in the scaled Linear Regression model.</p>
            </div>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={coefs} layout="vertical" margin={{ left: 40, right: 16 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5ece8" />
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="feature" width={150} tick={{ fontSize: 10.5 }} />
                <ReferenceLine x={0} stroke="#64748b" />
                <Tooltip formatter={(v) => [Number(v).toFixed(4), 'Coefficient']} />
                <Bar dataKey="coefficient" radius={[0, 4, 4, 0]}>
                  {coefs.map((c) => (
                    <Cell key={c.feature} fill={c.coefficient >= 0 ? '#1b7a57' : '#dc2626'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}
