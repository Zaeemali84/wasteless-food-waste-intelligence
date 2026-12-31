import React, { useEffect, useState } from 'react'
import { Layout } from './components/Layout'
import { fetchFilters, fetchHealth } from './api/client'
import Overview from './pages/Overview'
import ExploreData from './pages/ExploreData'
import EdaInsights from './pages/EdaInsights'

// Dynamically discover Partner B's pages once merged (zero merge conflicts!)
const optionalPages = import.meta.glob('./pages/*.jsx', { eager: true })

function MissingPagePlaceholder({ title, branch }) {
  return (
    <div className="card">
      <h2 style={{ marginTop: 0 }}>{title}</h2>
      <p style={{ color: 'var(--text-muted)' }}>
        This page will appear automatically once Partner B merges branch <code>{branch}</code>.
      </p>
    </div>
  )
}

const PredictionsPage = optionalPages['./pages/Predictions.jsx']?.default
const AiAssistantPage = optionalPages['./pages/AiAssistant.jsx']?.default
const AboutPage = optionalPages['./pages/AboutMethodology.jsx']?.default

const EMPTY_FILTERS = {
  start_date: '',
  end_date: '',
  category: '',
  day_of_week: '',
  special_event: '',
}

export default function App() {
  const [activePage, setActivePage] = useState('overview')
  const [filterOptions, setFilterOptions] = useState(null)
  const [filters, setFilters] = useState(EMPTY_FILTERS)
  const [apiHealth, setApiHealth] = useState(null)

  useEffect(() => {
    fetchHealth()
      .then(setApiHealth)
      .catch(() => setApiHealth({ status: 'offline' }))
    fetchFilters()
      .then(setFilterOptions)
      .catch(() => setFilterOptions(null))
  }, [])

  const resetFilters = () => setFilters(EMPTY_FILTERS)

  const renderPage = () => {
    switch (activePage) {
      case 'overview':
        return (
          <Overview
            filterOptions={filterOptions}
            filters={filters}
            onChangeFilters={setFilters}
            onResetFilters={resetFilters}
          />
        )
      case 'explore':
        return (
          <ExploreData
            filterOptions={filterOptions}
            filters={filters}
            onChangeFilters={setFilters}
            onResetFilters={resetFilters}
          />
        )
      case 'eda':
        return (
          <EdaInsights
            filterOptions={filterOptions}
            filters={filters}
            onChangeFilters={setFilters}
            onResetFilters={resetFilters}
          />
        )
      case 'predictions':
        return PredictionsPage ? (
          <PredictionsPage />
        ) : (
          <MissingPagePlaceholder title="Predictions" branch="feature/frontend-ai-ml" />
        )
      case 'assistant':
        return AiAssistantPage ? (
          <AiAssistantPage />
        ) : (
          <MissingPagePlaceholder title="AI Assistant" branch="feature/frontend-ai-ml" />
        )
      case 'about':
        return AboutPage ? (
          <AboutPage />
        ) : (
          <MissingPagePlaceholder title="About & Methodology" branch="feature/frontend-ai-ml" />
        )
      default:
        return null
    }
  }

  return (
    <Layout activePage={activePage} onSelectPage={setActivePage} apiHealth={apiHealth}>
      {renderPage()}
    </Layout>
  )
}
