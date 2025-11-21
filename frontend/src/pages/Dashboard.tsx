import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { casesAPI, notificationsAPI } from '../services/api';
import AccessibilityControls from '../components/AccessibilityControls';

interface Case {
  id: number;
  title: string;
  case_type: string;
  status: string;
  created_at: string;
  updated_at: string;
}

function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [cases, setCases] = useState<Case[]>([]);
  const [loading, setLoading] = useState(true);
  const [unreadNotifications, setUnreadNotifications] = useState(0);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [casesResponse, notificationsResponse] = await Promise.all([
        casesAPI.list(),
        notificationsAPI.list(true),
      ]);
      setCases(casesResponse.data);
      setUnreadNotifications(notificationsResponse.data.length);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      draft: '#6c757d',
      open: '#0066cc',
      preferences_collection: '#17a2b8',
      proposal_available: '#28a745',
      resolved: '#28a745',
      unresolved: '#dc3545',
    };
    return colors[status] || '#6c757d';
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  return (
    <div>
      <header className="header">
        <nav className="nav">
          <div>
            <h1>CREA</h1>
          </div>
          <ul className="nav-links">
            <li><Link to="/">Dashboard</Link></li>
            <li><Link to="/professionals">Find Professionals</Link></li>
            <li>
              <Link to="/notifications">
                Notifications {unreadNotifications > 0 && `(${unreadNotifications})`}
              </Link>
            </li>
            <li><Link to="/settings">Settings</Link></li>
            <li>
              <button onClick={logout} className="btn btn-secondary">Logout</button>
            </li>
          </ul>
        </nav>
      </header>

      <AccessibilityControls />

      <main id="main-content" className="container" style={{ marginTop: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
          <h2>Welcome, {user?.full_name}</h2>
          <Link to="/cases/new" className="btn btn-primary">
            Create New Case
          </Link>
        </div>

        <div className="card">
          <h3>My Cases</h3>
          {cases.length === 0 ? (
            <p>You don't have any cases yet. Create a new case to get started.</p>
          ) : (
            <div style={{ display: 'grid', gap: '1rem', marginTop: '1rem' }}>
              {cases.map((caseItem) => (
                <div
                  key={caseItem.id}
                  className="card"
                  style={{ cursor: 'pointer', border: `2px solid ${getStatusColor(caseItem.status)}` }}
                  onClick={() => navigate(`/cases/${caseItem.id}`)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => e.key === 'Enter' && navigate(`/cases/${caseItem.id}`)}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                    <div>
                      <h4>{caseItem.title}</h4>
                      <p style={{ color: '#666', marginTop: '0.5rem' }}>
                        Type: {caseItem.case_type.replace('_', ' ').toUpperCase()}
                      </p>
                      <p style={{ color: '#666', marginTop: '0.25rem' }}>
                        Created: {new Date(caseItem.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <div>
                      <span
                        style={{
                          padding: '0.25rem 0.75rem',
                          borderRadius: '4px',
                          backgroundColor: getStatusColor(caseItem.status),
                          color: 'white',
                          fontSize: '0.875rem',
                        }}
                      >
                        {caseItem.status.replace('_', ' ').toUpperCase()}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default Dashboard;
