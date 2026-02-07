import React, { useState, useEffect } from 'react';
import './App.css';

const StrangerThingsCareerCoach = () => {
  const [currentView, setCurrentView] = useState('dashboard');
  const [user, setUser] = useState(null);
  const [realities, setRealities] = useState([]);
  const [selectedReality, setSelectedReality] = useState(null);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({});
  const [analysisResult, setAnalysisResult] = useState(null);
  const API_BASE = 'http://localhost:5000/api';

  // ============= AUTH LOGIC =============
  const handleLogin = async (email, password) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('token', data.access_token);
        setUser(data.user);
        setCurrentView('dashboard');
        fetchRealities(data.access_token);
      }
    } catch (error) {
      console.error('Login failed:', error);
    }
    setLoading(false);
  };

  const handleRegister = async (email, username, password, name, cgpa) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, username, password, name, cgpa })
      });
      const data = await res.json();
      if (res.ok) {
        localStorage.setItem('token', data.access_token);
        setUser(data.user);
        setCurrentView('dashboard');
        fetchRealities(data.access_token);
      }
    } catch (error) {
      console.error('Registration failed:', error);
    }
    setLoading(false);
  };

  // ============= REALITY LOGIC =============
  const fetchRealities = async (token) => {
    try {
      const res = await fetch(`${API_BASE}/realities`, {
        headers: { 'Authorization': `Bearer ${token || localStorage.getItem('token')}` }
      });
      const data = await res.json();
      setRealities(data.realities);
    } catch (error) {
      console.error('Failed to fetch realities:', error);
    }
  };

  const createReality = async (name, description, target_roles, companies, skills) => {
    setLoading(true);
    try {
      const rolesList = target_roles ? target_roles.split(',').map(s => s.trim()).filter(s => s) : [];
      const companiesList = companies ? companies.split(',').map(s => s.trim()).filter(s => s) : [];

      const res = await fetch(`${API_BASE}/realities`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          name,
          description,
          target_roles: rolesList,
          companies: companiesList,
          skills: skills || {}
        })
      });
      if (res.ok) {
        fetchRealities();
        setCurrentView('dashboard');
      }
    } catch (error) {
      console.error('Failed to create reality:', error);
    }
    setLoading(false);
  };

  const forkReality = async (parentId, name) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/realities/${parentId}/fork`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({ name })
      });
      if (res.ok) {
        fetchRealities();
      }
    } catch (error) {
      console.error('Failed to fork reality:', error);
    }
    setLoading(false);
  };

  const updateReality = async (realityId, updates) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/realities/${realityId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(updates)
      });
      if (res.ok) {
        fetchRealities();
      }
    } catch (error) {
      console.error('Failed to update reality:', error);
    }
    setLoading(false);
  };

  const analyzeCareerPath = async (realityId) => {
    setLoading(true);
    setAnalysisResult(null);
    try {
      const res = await fetch(`${API_BASE}/coaching/analyze-path/${realityId}`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      const data = await res.json();
      if (res.ok) {
        setAnalysisResult({
          type: 'success',
          content: data.analysis,
          realityId: realityId
        });
      } else {
        setAnalysisResult({
          type: 'error',
          content: data.error || 'Unknown error occurred'
        });
      }
    } catch (error) {
      console.error('Analysis failed:', error);
      setAnalysisResult({
        type: 'error',
        content: error.message
      });
    }
    setLoading(false);
  };

  // ============= RENDER LOGIC =============
  if (!user) {
    return <AuthScreen onLogin={handleLogin} onRegister={handleRegister} />;
  }

  return (
    <div className="st-container">
      <header className="st-header">
        <div className="header-content">
          <div className="logo">
            <span className="glitch-text">PARALLEL REALITIES</span>
            <span className="subtitle">Career Guidance System</span>
          </div>
          <div className="user-badge">
            <span>{user.name || user.username}</span>
            <button onClick={() => { localStorage.clear(); setUser(null); }}>Exit</button>
          </div>
        </div>
      </header>

      <nav className="st-nav">
        <button
          className={`nav-btn ${currentView === 'dashboard' ? 'active' : ''}`}
          onClick={() => setCurrentView('dashboard')}
        >
          ◇ Dashboard
        </button>
        <button
          className={`nav-btn ${currentView === 'create' ? 'active' : ''}`}
          onClick={() => setCurrentView('create')}
        >
          ◆ Create Reality
        </button>
        <button
          className={`nav-btn ${currentView === 'compare' ? 'active' : ''}`}
          onClick={() => setCurrentView('compare')}
        >
          ◈ Compare Paths
        </button>
      </nav>

      <main className="st-main">
        {currentView === 'dashboard' && <DashboardView realities={realities} onSelectReality={setSelectedReality} onFork={forkReality} onAnalyze={analyzeCareerPath} selectedReality={selectedReality} onUpdate={updateReality} />}
        {currentView === 'create' && <CreateRealityView onCreate={createReality} />}
        {currentView === 'compare' && <CompareView realities={realities} />}
      </main>

      <div className="background-effect"></div>
    </div>
  );
};

// ============= AUTH SCREEN =============
const AuthScreen = ({ onLogin, onRegister }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({});

  const handleSubmit = (e) => {
    e.preventDefault();
    if (isLogin) {
      onLogin(formData.email, formData.password);
    } else {
      onRegister(formData.email, formData.username, formData.password, formData.name, parseFloat(formData.cgpa) || 0);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1 className="glitch-text">STRANGER THINGS</h1>
          <p>Career Guidance Protocol Activated</p>
        </div>

        <form onSubmit={handleSubmit}>
          <input
            type="email"
            placeholder="Email"
            value={formData.email || ''}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
            required
          />
          {!isLogin && (
            <>
              <input
                type="text"
                placeholder="Username"
                value={formData.username || ''}
                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                required
              />
              <input
                type="text"
                placeholder="Full Name"
                value={formData.name || ''}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              />
              <input
                type="number"
                step="0.01"
                placeholder="CGPA"
                value={formData.cgpa || ''}
                onChange={(e) => setFormData({ ...formData, cgpa: e.target.value })}
              />
            </>
          )}
          <input
            type="password"
            placeholder="Password"
            value={formData.password || ''}
            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
            required
          />

          <button type="submit" className="auth-btn">
            {isLogin ? 'ENTER THE UPSIDE DOWN' : 'CREATE ACCOUNT'}
          </button>
        </form>

        <button
          className="toggle-auth"
          onClick={() => setIsLogin(!isLogin)}
        >
          {isLogin ? 'Need an account?' : 'Already have one?'}
        </button>
      </div>
    </div>
  );
};

// ============= DASHBOARD VIEW =============
const DashboardView = ({ realities, onSelectReality, onFork, onAnalyze, selectedReality, onUpdate }) => {
  const [editMode, setEditMode] = useState(false);
  const [editData, setEditData] = useState({});

  useEffect(() => {
    if (selectedReality) {
      const found = realities.find(r => r.id === selectedReality.id);
      if (found) onSelectReality(found);
    }
  }, [realities]);

  const handleEditSave = () => {
    if (selectedReality) {
      onUpdate(selectedReality.id, editData);
      setEditMode(false);
    }
  };

  return (
    <div className="dashboard">
      <section className="realities-section">
        <h2>YOUR PARALLEL REALITIES</h2>
        <div className="realities-grid">
          {realities.map(reality => (
            <div
              key={reality.id}
              className={`reality-card ${selectedReality?.id === reality.id ? 'selected' : ''}`}
              onClick={() => onSelectReality(reality)}
            >
              <div className="reality-fork-indicator">
                {reality.parent_id && '↳'}
              </div>
              <h3>{reality.name}</h3>
              <p className="reality-time">
                Created {new Date(reality.created_at).toLocaleDateString()}
              </p>
              <div className="reality-stats">
                <span>{reality.children_count} branches</span>
              </div>
            </div>
          ))}
        </div>
      </section>

      {selectedReality && (
        <section className="reality-detail">
          <div className="detail-header">
            <h2>{selectedReality.name}</h2>
            <div className="detail-actions">
              <button onClick={() => onAnalyze(selectedReality.id)} className="action-btn analyze">
                🔮 AI Analysis
              </button>
              <button onClick={() => onFork(selectedReality.id, `${selectedReality.name} (Branch)`)} className="action-btn fork">
                ⚡ Fork Path
              </button>
              <button onClick={() => setEditMode(!editMode)} className="action-btn edit">
                ✏️ {editMode ? 'Cancel' : 'Edit'}
              </button>
            </div>
          </div>

          {editMode ? (
            <div className="edit-form">
              <input
                type="text"
                placeholder="Description"
                defaultValue={selectedReality.description}
                onChange={(e) => setEditData({ ...editData, description: e.target.value })}
              />
              <textarea
                placeholder="Target Roles (comma separated)"
                defaultValue={selectedReality.target_roles?.join(', ')}
                onChange={(e) => setEditData({ ...editData, target_roles: e.target.value.split(',').map(s => s.trim()) })}
              />
              <textarea
                placeholder="Target Companies (comma separated)"
                defaultValue={selectedReality.companies?.join(', ')}
                onChange={(e) => setEditData({ ...editData, companies: e.target.value.split(',').map(s => s.trim()) })}
              />
              <button onClick={handleEditSave} className="save-btn">Save Changes</button>
            </div>
          ) : (
            <div className="detail-content">
              <div className="info-grid">
                <div className="info-card">
                  <h4>Target Roles</h4>
                  <p>{selectedReality.target_roles?.join(', ') || 'Not specified'}</p>
                </div>
                <div className="info-card">
                  <h4>Target Companies</h4>
                  <p>{selectedReality.companies?.join(', ') || 'Not specified'}</p>
                </div>
                <div className="info-card">
                  <h4>Skills Focus</h4>
                  <p>{selectedReality.skills?.technical?.slice(0, 3).join(', ') || 'Not specified'}</p>
                </div>
              </div>
            </div>
          )}
        </section>
      )}

      {analysisResult && (
        <section className="analysis-panel">
          <div className="analysis-header">
            <h2>🔮 AI ANALYSIS RESULTS</h2>
            <button onClick={() => setAnalysisResult(null)} className="close-btn">✕</button>
          </div>
          <div className={`analysis-content ${analysisResult.type}`}>
            {analysisResult.type === 'success' ? (
              <pre className="analysis-text">{analysisResult.content}</pre>
            ) : (
              <div className="analysis-error">
                <strong>Error:</strong> {analysisResult.content}
              </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
};

// ============= CREATE REALITY VIEW =============
const CreateRealityView = ({ onCreate }) => {
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    target_roles: '',
    companies: '',
    skills: ''
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    const skillsList = formData.skills ? formData.skills.split(',').map(s => s.trim()).filter(s => s) : [];
    onCreate(
      formData.name,
      formData.description,
      formData.target_roles,
      formData.companies,
      { technical: skillsList }
    );
    setFormData({ name: '', description: '', target_roles: '', companies: '', skills: '' });
  };

  return (
    <div className="create-reality">
      <h2>INITIALIZE NEW REALITY</h2>
      <form onSubmit={handleSubmit} className="reality-form">
        <input
          type="text"
          placeholder="Reality Name (e.g., 'Software Engineer Path')"
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          required
        />
        <textarea
          placeholder="Description & Strategy"
          value={formData.description}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
        />
        <textarea
          placeholder="Target Roles (comma separated)"
          value={formData.target_roles}
          onChange={(e) => setFormData({ ...formData, target_roles: e.target.value })}
        />
        <textarea
          placeholder="Target Companies (comma separated)"
          value={formData.companies}
          onChange={(e) => setFormData({ ...formData, companies: e.target.value })}
        />
        <textarea
          placeholder="Skills (comma separated, e.g., Python, JavaScript, React)"
          value={formData.skills}
          onChange={(e) => setFormData({ ...formData, skills: e.target.value })}
        />
        <button type="submit" className="create-btn">CREATE REALITY</button>
      </form>
    </div>
  );
};

// ============= COMPARE VIEW =============
const CompareView = ({ realities }) => {
  const [reality1, setReality1] = useState('');
  const [reality2, setReality2] = useState('');
  const [comparison, setComparison] = useState(null);

  const handleCompare = async () => {
    if (!reality1 || !reality2) return;
    try {
      const res = await fetch(`http://localhost:5000/api/realities/${reality1}/compare/${reality2}`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      const data = await res.json();
      setComparison(data);
    } catch (error) {
      console.error('Comparison failed:', error);
    }
  };

  return (
    <div className="compare-view">
      <h2>REALITY COLLISION ANALYSIS</h2>
      <div className="compare-controls">
        <select value={reality1} onChange={(e) => setReality1(e.target.value)}>
          <option value="">Select First Path</option>
          {realities.map(r => <option key={r.id} value={r.id}>{r.name}</option>)}
        </select>
        <span>VS</span>
        <select value={reality2} onChange={(e) => setReality2(e.target.value)}>
          <option value="">Select Second Path</option>
          {realities.map(r => <option key={r.id} value={r.id}>{r.name}</option>)}
        </select>
        <button onClick={handleCompare} className="compare-btn">ANALYZE</button>
      </div>

      {comparison && (
        <div className="comparison-result">
          <div className="vs-header">
            <h3>{comparison.reality1.name}</h3>
            <span>vs</span>
            <h3>{comparison.reality2.name}</h3>
          </div>
          <div className="divergences">
            <div className="divergence-card">
              <h4>Skills Divergence</h4>
              <div className="skill-sets">
                <div className="only-first">
                  <strong>Only in Path 1:</strong>
                  <ul>{comparison.differences.skills_divergence.in_first_only.map((s, i) => <li key={i}>{s}</li>)}</ul>
                </div>
                <div className="common">
                  <strong>Common:</strong>
                  <ul>
                    {comparison.differences.skills_divergence.common.length > 0 ? (
                      comparison.differences.skills_divergence.common.map((s, i) => <li key={i}>✓ {s}</li>)
                    ) : (
                      <li style={{ color: '#888', fontStyle: 'italic' }}>No common skills found. Add skills to your realities to see commonalities.</li>
                    )}
                  </ul>
                </div>
                <div className="only-second">
                  <strong>Only in Path 2:</strong>
                  <ul>{comparison.differences.skills_divergence.in_second_only.map((s, i) => <li key={i}>{s}</li>)}</ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default StrangerThingsCareerCoach;
