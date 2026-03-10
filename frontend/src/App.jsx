import { useState, useRef, useCallback } from 'react'
import './App.css'

const API_BASE = 'http://localhost:8000'

/* ─── Gauge Component ─── */
function CircularGauge({ value, label, colorClass = 'blue', size = 180 }) {
  const radius = (size - 24) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (value / 100) * circumference

  return (
    <div className="gauge-container">
      <svg className="gauge-svg" width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <defs>
          <linearGradient id="gaugeGradientBlue" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#3b82f6" />
            <stop offset="100%" stopColor="#60a5fa" />
          </linearGradient>
          <linearGradient id="gaugeGradientEmerald" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#10b981" />
            <stop offset="100%" stopColor="#34d399" />
          </linearGradient>
          <linearGradient id="gaugeGradientPurple" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#8b5cf6" />
            <stop offset="100%" stopColor="#a78bfa" />
          </linearGradient>
        </defs>
        <circle className="gauge-bg" cx={size / 2} cy={size / 2} r={radius} />
        <circle
          className={`gauge-fill ${colorClass}`}
          cx={size / 2}
          cy={size / 2}
          r={radius}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ stroke: `url(#gaugeGradient${colorClass.charAt(0).toUpperCase() + colorClass.slice(1)})` }}
        />
        <text
          x={size / 2}
          y={size / 2 - 6}
          textAnchor="middle"
          dominantBaseline="central"
          className="gauge-center-text"
          transform={`rotate(90, ${size / 2}, ${size / 2})`}
        >
          {Math.round(value)}%
        </text>
        <text
          x={size / 2}
          y={size / 2 + 24}
          textAnchor="middle"
          dominantBaseline="central"
          className="gauge-label"
          transform={`rotate(90, ${size / 2}, ${size / 2})`}
        >
          {label}
        </text>
      </svg>
    </div>
  )
}

/* ─── Score Card ─── */
function ScoreCard({ label, value, suffix = '%', colorClass = 'blue' }) {
  return (
    <div className={`score-card ${colorClass}`}>
      <div className="score-label">{label}</div>
      <div className={`score-value ${colorClass}`}>
        {typeof value === 'number' ? Math.round(value) : value}
        <span className="score-suffix">{suffix}</span>
      </div>
    </div>
  )
}

/* ─── ATS Bar ─── */
function ATSBar({ label, score, colorClass = 'blue' }) {
  return (
    <div className="ats-bar-group">
      <div className="ats-bar-header">
        <span className="ats-bar-label">{label}</span>
        <span className="ats-bar-value">{Math.round(score)}%</span>
      </div>
      <div className="ats-bar-track">
        <div
          className={`ats-bar-fill ${colorClass}`}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  )
}

/* ─── Main App ─── */
function App() {
  const [file, setFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [resumeText, setResumeText] = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [activeTab, setActiveTab] = useState('skills')
  const fileInputRef = useRef(null)

  const handleFileChange = useCallback((e) => {
    const selected = e.target.files[0]
    if (selected) {
      const ext = selected.name.split('.').pop().toLowerCase()
      if (!['pdf', 'docx'].includes(ext)) {
        setError('Please upload a PDF or DOCX file.')
        return
      }
      setFile(selected)
      setResumeText('')
      setError(null)
    }
  }, [])

  const handleDrop = useCallback((e) => {
    e.preventDefault()
    setDragOver(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped) {
      const ext = dropped.name.split('.').pop().toLowerCase()
      if (!['pdf', 'docx'].includes(ext)) {
        setError('Please upload a PDF or DOCX file.')
        return
      }
      setFile(dropped)
      setResumeText('')
      setError(null)
    }
  }, [])

  const handleDragOver = useCallback((e) => {
    e.preventDefault()
    setDragOver(true)
  }, [])

  const handleDragLeave = useCallback(() => {
    setDragOver(false)
  }, [])

  const handleAnalyze = async () => {
    if (!file && !resumeText.trim()) {
      setError('Please upload a resume or paste resume text.')
      return
    }
    if (!jobDescription.trim()) {
      setError('Please enter a job description.')
      return
    }

    setLoading(true)
    setError(null)
    setResults(null)

    try {
      let response

      if (file) {
        const formData = new FormData()
        formData.append('resume', file)
        formData.append('job_description', jobDescription)

        response = await fetch(`${API_BASE}/api/analyze`, {
          method: 'POST',
          body: formData,
        })
      } else {
        const formData = new FormData()
        formData.append('resume_text', resumeText)
        formData.append('job_description', jobDescription)

        response = await fetch(`${API_BASE}/api/analyze-text`, {
          method: 'POST',
          body: formData,
        })
      }

      if (!response.ok) {
        const errData = await response.json()
        throw new Error(errData.detail || 'Analysis failed')
      }

      const data = await response.json()
      if (data.success) {
        setResults(data.data)
      } else {
        throw new Error('Analysis returned unsuccessful result')
      }
    } catch (err) {
      setError(err.message || 'Failed to connect to the server. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setFile(null)
    setJobDescription('')
    setResumeText('')
    setResults(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  return (
    <>
      {/* Navbar */}
      <nav className="navbar">
        <div className="navbar-inner">
          <div className="logo">
            <img src="/logo.png" alt="ResuMatch Logo" className="logo-img" />
            <span className="logo-text">ResuMatch</span>
          </div>
          <span className="nav-badge">AI-Powered</span>
        </div>
      </nav>

      <div className="app-container">
        {/* Hero */}
        <section className="hero">
          <h1>
            AI-Powered <span className="highlight">Resume Analysis</span>
          </h1>
          <p>
            Upload your resume, paste a job description, and get instant AI-powered
            matching insights, skill gap analysis, and improvement suggestions.
          </p>
        </section>

        {/* Input Section */}
        {!results && (
          <div className="fade-in">
            <div className="input-grid">
              {/* Resume Upload */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon blue">📄</div>
                  <h3>Resume Upload</h3>
                </div>
                <div className="card-body">
                  <div
                    className={`upload-zone ${file ? 'active' : ''} ${dragOver ? 'dragover' : ''}`}
                    onClick={() => fileInputRef.current?.click()}
                    onDrop={handleDrop}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                  >
                    <div className="upload-icon">
                      {file ? '✅' : '📤'}
                    </div>
                    <div className="upload-text">
                      <h4>{file ? 'File Selected' : 'Drop your resume here'}</h4>
                      <p>{file ? '' : 'or click to browse · PDF, DOCX supported'}</p>
                    </div>
                    {file && (
                      <div className="upload-file-name">
                        📎 {file.name}
                      </div>
                    )}
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".pdf,.docx"
                      onChange={handleFileChange}
                      style={{ display: 'none' }}
                      id="resume-upload"
                    />
                  </div>
                  <div style={{ textAlign: 'center', margin: '16px 0 12px', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                    — or paste resume text below —
                  </div>
                  <textarea
                    className="jd-textarea"
                    placeholder="Paste your resume content here..."
                    value={resumeText}
                    onChange={(e) => { setResumeText(e.target.value); setFile(null); }}
                    style={{ minHeight: '120px' }}
                    id="resume-text-input"
                  />
                </div>
              </div>

              {/* Job Description */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon emerald">💼</div>
                  <h3>Job Description</h3>
                </div>
                <div className="card-body">
                  <textarea
                    className="jd-textarea"
                    placeholder="Paste the job description here...&#10;&#10;Example:&#10;We are looking for a Full Stack Developer with 3+ years of experience in React, Node.js, Python, and cloud technologies (AWS/GCP). Experience with databases (PostgreSQL, MongoDB) and CI/CD pipelines is required..."
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    style={{ minHeight: '340px' }}
                    id="jd-input"
                  />
                </div>
              </div>
            </div>

            {/* Error */}
            {error && (
              <div style={{
                textAlign: 'center',
                padding: '12px 20px',
                marginBottom: '20px',
                borderRadius: 'var(--radius-md)',
                background: 'rgba(239, 68, 68, 0.1)',
                border: '1px solid rgba(239, 68, 68, 0.25)',
                color: 'var(--accent-red-light)',
                fontSize: '0.9rem',
              }}>
                ⚠️ {error}
              </div>
            )}

            {/* Analyze Button */}
            <div className="analyze-btn-wrapper">
              <button
                className="btn btn-primary"
                onClick={handleAnalyze}
                disabled={loading || (!file && !resumeText.trim()) || !jobDescription.trim()}
                id="analyze-btn"
              >
                {loading ? <div className="spinner" /> : '🚀'}
                {loading ? 'Analyzing...' : 'Analyze Match'}
              </button>
            </div>
          </div>
        )}

        {/* Loading Overlay */}
        {loading && (
          <div className="loading-overlay">
            <div className="loading-content">
              <div className="loading-pulse">🧠</div>
              <div className="loading-text">Analyzing your resume...</div>
              <div className="loading-subtext">Running AI matching, skill extraction, and ATS simulation</div>
            </div>
          </div>
        )}

        {/* ─── Results Dashboard ─── */}
        {results && (
          <div className="results-section">
            {/* Back / Reset */}
            <div style={{ marginBottom: '24px' }}>
              <button className="btn btn-secondary" onClick={handleReset} id="reset-btn">
                ← New Analysis
              </button>
            </div>

            {/* Score Cards */}
            <div className="score-grid stagger-children">
              <ScoreCard label="Overall Match" value={results.overall_match_score} colorClass="blue" />
              <ScoreCard label="Skill Match" value={results.skill_match_score} colorClass="emerald" />
              <ScoreCard label="Semantic Match" value={results.semantic_match_score} colorClass="purple" />
              <ScoreCard label="ATS Score" value={results.ats_score?.overall} colorClass="amber" />
            </div>

            {/* Main Results Grid */}
            <div className="details-grid">
              {/* LEFT — Score Gauges + ATS */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon blue">📊</div>
                  <h3>Match Analysis</h3>
                </div>
                <div className="card-body">
                  <div style={{ display: 'flex', justifyContent: 'center', gap: '24px', flexWrap: 'wrap', marginBottom: '24px' }}>
                    <CircularGauge value={results.overall_match_score} label="Overall" colorClass="blue" size={160} />
                    <CircularGauge value={results.ats_score?.overall || 0} label="ATS Score" colorClass="emerald" size={160} />
                  </div>

                  <h4 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-primary)', marginBottom: '16px' }}>
                    ATS Score Breakdown
                  </h4>
                  <div className="ats-breakdown">
                    {results.ats_score && Object.entries(results.ats_score)
                      .filter(([key]) => key !== 'overall')
                      .map(([key, val]) => (
                        <ATSBar
                          key={key}
                          label={key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                          score={val.score}
                          colorClass={
                            val.score >= 80 ? 'emerald' :
                            val.score >= 60 ? 'blue' :
                            val.score >= 40 ? 'amber' : 'red'
                          }
                        />
                      ))
                    }
                  </div>
                </div>
              </div>

              {/* RIGHT — Skills */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon emerald">🎯</div>
                  <h3>Skills Analysis</h3>
                </div>
                <div className="card-body">
                  {/* Matched Skills */}
                  <h4 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-emerald-light)', marginBottom: '12px' }}>
                    ✅ Matched Skills ({results.matched_skills?.length || 0})
                  </h4>
                  <div className="skills-container" style={{ marginBottom: '24px' }}>
                    {results.matched_skills?.length > 0
                      ? results.matched_skills.map((s, i) => (
                          <span key={i} className="skill-chip matched">✓ {s}</span>
                        ))
                      : <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No matching skills found</span>
                    }
                  </div>

                  {/* Missing Skills */}
                  <h4 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-red-light)', marginBottom: '12px' }}>
                    ❌ Missing Skills ({results.missing_skills?.length || 0})
                  </h4>
                  <div className="skills-container" style={{ marginBottom: '24px' }}>
                    {results.missing_skills?.length > 0
                      ? results.missing_skills.map((s, i) => (
                          <span key={i} className="skill-chip missing">✗ {s}</span>
                        ))
                      : <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No missing skills detected — great match!</span>
                    }
                  </div>

                  {/* Resume Skills */}
                  <h4 style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-blue-light)', marginBottom: '12px' }}>
                    📋 All Resume Skills ({results.resume_data?.skills?.length || 0})
                  </h4>
                  <div className="skills-container">
                    {results.resume_data?.skills?.map((s, i) => (
                      <span key={i} className="skill-chip resume">{s}</span>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Resume Parsed Info + Keywords */}
            <div className="details-grid">
              {/* Resume Info */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon purple">👤</div>
                  <h3>Parsed Resume Data</h3>
                </div>
                <div className="card-body">
                  <div className="tabs">
                    {['skills', 'experience', 'education', 'projects', 'certifications'].map(tab => (
                      <button
                        key={tab}
                        className={`tab-btn ${activeTab === tab ? 'active' : ''}`}
                        onClick={() => setActiveTab(tab)}
                      >
                        {tab.charAt(0).toUpperCase() + tab.slice(1)}
                      </button>
                    ))}
                  </div>

                  {/* Resume Info Top */}
                  <div className="resume-info" style={{ marginBottom: '16px' }}>
                    <div className="resume-info-row">
                      <span className="resume-info-label">Name:</span>
                      <span className="resume-info-value">{results.resume_data?.name || 'N/A'}</span>
                    </div>
                    <div className="resume-info-row">
                      <span className="resume-info-label">Email:</span>
                      <span className="resume-info-value">{results.resume_data?.email || 'N/A'}</span>
                    </div>
                    <div className="resume-info-row">
                      <span className="resume-info-label">Experience:</span>
                      <span className="resume-info-value">{results.resume_data?.years_of_experience || 0} years</span>
                    </div>
                  </div>

                  {/* Tab Content */}
                  <div className="info-list">
                    {activeTab === 'skills' && results.resume_data?.skills?.map((item, i) => (
                      <div key={i} className="info-list-item">{item}</div>
                    ))}
                    {activeTab === 'experience' && results.resume_data?.experience?.map((item, i) => (
                      <div key={i} className="info-list-item">{item}</div>
                    ))}
                    {activeTab === 'education' && results.resume_data?.education?.map((item, i) => (
                      <div key={i} className="info-list-item">{item}</div>
                    ))}
                    {activeTab === 'projects' && results.resume_data?.projects?.map((item, i) => (
                      <div key={i} className="info-list-item">{item}</div>
                    ))}
                    {activeTab === 'certifications' && results.resume_data?.certifications?.map((item, i) => (
                      <div key={i} className="info-list-item">{item}</div>
                    ))}
                    {(() => {
                      const items = results.resume_data?.[activeTab]
                      if (!items || items.length === 0) {
                        return (
                          <div className="empty-state" style={{ padding: '20px' }}>
                            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                              No {activeTab} data extracted from the resume.
                            </p>
                          </div>
                        )
                      }
                      return null
                    })()}
                  </div>
                </div>
              </div>

              {/* Keyword Optimization */}
              <div className="glass-card">
                <div className="card-header">
                  <div className="card-header-icon amber">🔑</div>
                  <h3>Keyword Optimization</h3>
                </div>
                <div className="card-body">
                  <table className="keyword-table">
                    <thead>
                      <tr>
                        <th>Keyword</th>
                        <th>In JD</th>
                        <th>In Resume</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {results.keyword_optimization?.slice(0, 15).map((kw, i) => (
                        <tr key={i}>
                          <td style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{kw.keyword}</td>
                          <td>{kw.jd_frequency}×</td>
                          <td>{kw.resume_frequency}×</td>
                          <td>
                            <span className={`keyword-status ${kw.status}`}>
                              {kw.status === 'present' ? '● Present' : '○ Missing'}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            {/* Suggestions */}
            <div className="glass-card" style={{ marginBottom: '32px' }}>
              <div className="card-header">
                <div className="card-header-icon blue">💡</div>
                <h3>AI Improvement Suggestions</h3>
              </div>
              <div className="card-body">
                <div className="suggestions-list stagger-children">
                  {results.suggestions?.map((suggestion, i) => (
                    <div key={i} className="suggestion-item">
                      <div className="suggestion-icon">{suggestion.icon}</div>
                      <div className="suggestion-content">
                        <h4>
                          {suggestion.title}
                          <span className={`suggestion-priority ${suggestion.priority}`}>
                            {suggestion.priority}
                          </span>
                        </h4>
                        <p>{suggestion.description}</p>
                        {suggestion.skills && (
                          <div className="skills-container" style={{ marginTop: '10px' }}>
                            {suggestion.skills.map((s, j) => (
                              <span key={j} className="skill-chip missing">+ {s}</span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <footer className="footer">
          <p>
            Built with ❤️ by <span className="brand">ResuMatch</span> · AI-Powered Resume Analysis Engine
          </p>
        </footer>
      </div>
    </>
  )
}

export default App
