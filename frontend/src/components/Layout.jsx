import React, { useState } from 'react'
import {
  LayoutDashboard,
  Table2,
  BarChart3,
  TrendingUp,
  MessageSquareText,
  BookOpen,
  Leaf,
  Menu,
  X,
} from 'lucide-react'

export const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'explore', label: 'Explore Data', icon: Table2 },
  { id: 'eda', label: 'EDA & Insights', icon: BarChart3 },
  { id: 'predictions', label: 'Predictions', icon: TrendingUp },
  { id: 'assistant', label: 'AI Assistant', icon: MessageSquareText },
  { id: 'about', label: 'About & Methodology', icon: BookOpen },
]

export function Layout({ activePage, onSelectPage, apiHealth, children }) {
  const [menuOpen, setMenuOpen] = useState(false)

  const handleNav = (id) => {
    onSelectPage(id)
    setMenuOpen(false)
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${menuOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-icon">
            <Leaf size={20} />
          </div>
          <div>
            <div className="brand-name">WasteLess</div>
            <div className="brand-sub">Food Waste Intelligence</div>
          </div>
          <button
            className="mobile-close"
            onClick={() => setMenuOpen(false)}
            aria-label="Close navigation"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="nav-list" aria-label="Primary navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon
            const isActive = activePage === item.id
            return (
              <button
                key={item.id}
                type="button"
                className={`nav-item ${isActive ? 'nav-item-active' : ''}`}
                onClick={() => handleNav(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>

        <div className="sidebar-footer">
          <div className="status-row">
            <span
              className={`status-dot ${apiHealth?.status === 'ok' ? 'status-ok' : 'status-off'}`}
            />
            <span>{apiHealth?.status === 'ok' ? 'API Connected' : 'Connecting API...'}</span>
          </div>
          <div className="status-meta">
            <span>Model: {apiHealth?.model_loaded ? 'Ready' : '—'}</span>
            <span>RAG: {apiHealth?.faiss_loaded ? 'Ready' : '—'}</span>
          </div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <button
            className="mobile-menu-btn"
            onClick={() => setMenuOpen(true)}
            aria-label="Open navigation"
          >
            <Menu size={20} />
          </button>
          <div className="topbar-title">
            {NAV_ITEMS.find((n) => n.id === activePage)?.label || 'WasteLess'}
          </div>
          <div className="topbar-legend">
            <span className="legend-dot measured" /> Measured
            <span className="legend-dot estimate" /> Estimate
            <span className="legend-dot rec" /> Recommendation
          </div>
        </header>

        <main className="content">{children}</main>
      </div>
    </div>
  )
}
