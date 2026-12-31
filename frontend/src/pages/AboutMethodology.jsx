import React, { useEffect, useState } from 'react'
import { ExternalLink } from 'lucide-react'
import { fetchModelInfo } from '../api/client'
import { Badge } from '../components/Badge'

export default function AboutMethodology() {
  const [info, setInfo] = useState(null)

  useEffect(() => {
    fetchModelInfo().then(setInfo).catch(() => setInfo(null))
  }, [])

  const excluded = info?.metadata?.excluded_features || {}

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>About & Methodology</h1>
          <p>
            Dataset source, cleaning rules, feature-leakage audit, ML evaluation strategy, RAG
            design, and platform limitations.
          </p>
        </div>
        <Badge type="measured">Documentation</Badge>
      </div>

      <div className="chart-grid-2">
        <div className="card">
          <div className="card-header">
            <h2>Dataset Source & Rules</h2>
          </div>
          <p style={{ fontSize: '0.87rem', marginTop: 0 }}>
            <strong>Kaggle Competition:</strong>{' '}
            <a
              href="https://www.kaggle.com/competitions/messy-food-waste-prediction-dataset"
              target="_blank"
              rel="noreferrer"
              style={{ color: 'var(--primary)' }}
            >
              Messy Food Waste Prediction Dataset <ExternalLink size={12} />
            </a>
          </p>
          <ul style={{ fontSize: '0.85rem', paddingLeft: 18, color: 'var(--text)' }}>
            <li>
              <strong>Competition quirk:</strong> <code>test.csv</code> mirrors{' '}
              <code>train.csv</code> features and <code>submission.csv</code> mirrors{' '}
              <code>train.csv</code> targets. Evaluation strictly uses a chronological 80/20 split
              of cleaned <code>train.csv</code> only.
            </li>
            <li>
              <strong>License / redistribution:</strong> Raw files (<code>data/raw/</code>) are
              kept gitignored and never redistributed.
            </li>
            <li>
              <strong>Coverage:</strong> <code>867</code> unique daily records from{' '}
              <code>2022-01-01</code> to <code>2024-09-26</code> (1,000-day span).
            </li>
          </ul>
        </div>

        <div className="card">
          <div className="card-header">
            <h2>Data Cleaning Summary</h2>
          </div>
          <ul style={{ fontSize: '0.85rem', paddingLeft: 18, marginTop: 0 }}>
            <li>
              <strong>Near-duplicate dates:</strong> <code>911 → 867</code> rows (44 same-date
              pairs; kept lowest <code>ID</code>).
            </li>
            <li>
              <strong>Date vs day_of_week:</strong> 0 unparseable dates, 0 mismatches.
            </li>
            <li>
              <strong>Casing & missingness:</strong> Standardized <code>waste_category</code>{' '}
              (5 → 4) and <code>staff_experience</code> (156 missing labeled <code>Unknown</code>).
            </li>
            <li>
              <strong>Temperature anomalies:</strong> 21 sentinel spikes (≤0°C / ≥45°C) preserved
              in <code>temperature_C_raw</code> and set to <code>NaN</code> for training-only
              imputation.
            </li>
            <li>
              <strong>High-volume outliers:</strong> 22 rows with <code>meals_served &gt; 500</code>{' '}
              flagged rather than blindly deleted.
            </li>
          </ul>
        </div>
      </div>

      <div className="card" style={{ marginBottom: 18 }}>
        <div className="card-header">
          <div>
            <h2>Excluded Features & Leakage Audit</h2>
            <p>Why certain columns are deliberately kept out of the Linear Regression pipeline.</p>
          </div>
          <Badge type="estimate">Leakage Control</Badge>
        </div>
        <div className="insights-list">
          {Object.entries(excluded).length > 0 ? (
            Object.entries(excluded).map(([feat, reason]) => (
              <div key={feat} className="insight-item">
                <strong>
                  <code>{feat}</code>
                </strong>
                {reason}
              </div>
            ))
          ) : (
            <div className="insight-item">
              <strong>
                <code>waste_category</code> &amp; <code>waste_per_meal_kg</code>
              </strong>
              Excluded from model inputs to prevent post-hoc target leakage. Full audit loaded live
              from <code>/api/model-info</code>.
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <h2>Label Legend & Limitations</h2>
        </div>
        <div className="insights-list">
          <div className="insight-item">
            <Badge type="measured">Measured Data</Badge>
            <p style={{ margin: '8px 0 0' }}>
              Exact totals, averages, tables, and charts computed directly by FastAPI/Pandas from{' '}
              <code>cleaned_food_waste.csv</code>.
            </p>
          </div>
          <div className="insight-item">
            <Badge type="estimate">Model Estimate</Badge>
            <p style={{ margin: '8px 0 0' }}>
              Outputs from Scikit-learn Linear Regression clipped to <code>≥ 0 kg</code>. Not a live
              operational guarantee.
            </p>
          </div>
          <div className="insight-item">
            <Badge type="recommendation">Recommendation</Badge>
            <p style={{ margin: '8px 0 0' }}>
              Waste-reduction and food-storage guidance retrieved from USDA, FDA, EPA, and FAO
              documents. <strong>Not food-safety certification.</strong>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
