import React from 'react'

const VARIANTS = {
  measured: { label: 'Measured Data', className: 'badge badge-measured' },
  model_estimate: { label: 'Model Estimate', className: 'badge badge-estimate' },
  recommendation: { label: 'Recommendation', className: 'badge badge-rec' },
  warning: { label: 'Flagged Outlier', className: 'badge badge-warning' },
}

export function Badge({ type = 'measured', children }) {
  const meta = VARIANTS[type] || VARIANTS.measured
  return <span className={meta.className}>{children || meta.label}</span>
}

export function LoadingState({ message = 'Loading live data from WasteLess API...' }) {
  return (
    <div className="state-box">
      <div className="spinner" />
      <p>{message}</p>
      <span className="state-hint">
        Note: On Render free tier, the backend may take ~50s to wake up after 15 min idle.
      </span>
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state-box state-error">
      <strong>Unable to load live data</strong>
      <p>{message}</p>
      {onRetry && (
        <button className="btn btn-secondary" onClick={onRetry}>
          Retry
        </button>
      )}
    </div>
  )
}
