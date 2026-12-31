import React from 'react'
import { Badge } from './Badge'

export function KpiCard({ title, value, subtitle, icon: Icon, badgeType = 'measured', badgeText }) {
  return (
    <div className="kpi-card">
      <div className="kpi-top">
        <span className="kpi-title">{title}</span>
        {Icon && (
          <span className="kpi-icon">
            <Icon size={18} />
          </span>
        )}
      </div>
      <div className="kpi-value">{value}</div>
      <div className="kpi-footer">
        {subtitle && <span className="kpi-subtitle">{subtitle}</span>}
        {badgeType && <Badge type={badgeType}>{badgeText}</Badge>}
      </div>
    </div>
  )
}
