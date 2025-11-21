import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { casesAPI, assetsAPI, preferencesAPI, meetingsAPI } from '../services/api';

interface CaseData {
  id: number;
  title: string;
  description?: string;
  case_type: string;
  status: string;
  country: string;
  preference_method: string;
  point_budget: number;
  allocation_result?: string;
  fairness_metrics?: string;
}

interface Asset {
  id: number;
  name: string;
  description?: string;
  asset_type: string;
  is_divisible: boolean;
  estimated_value?: number;
}

function CaseDetail() {
  const { caseId } = useParams<{ caseId: string }>();
  const navigate = useNavigate();
  const [caseData, setCaseData] = useState<CaseData | null>(null);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [preferences, setPreferences] = useState<Record<number, number>>({});
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'assets' | 'preferences' | 'meetings'>('overview');

  useEffect(() => {
    loadCaseData();
  }, [caseId]);

  const loadCaseData = async () => {
    try {
      const [caseResponse, assetsResponse, preferencesResponse] = await Promise.all([
        casesAPI.get(Number(caseId)),
        assetsAPI.list(Number(caseId)),
        preferencesAPI.getMyPreferences(Number(caseId)).catch(() => ({ data: [] })),
      ]);

      setCaseData(caseResponse.data);
      setAssets(assetsResponse.data);

      const prefMap: Record<number, number> = {};
      preferencesResponse.data.forEach((pref: any) => {
        prefMap[pref.asset_id] = pref.value;
      });
      setPreferences(prefMap);
    } catch (error) {
      console.error('Failed to load case data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePreferenceChange = (assetId: number, value: number) => {
    setPreferences({ ...preferences, [assetId]: value });
  };

  const handleSubmitPreferences = async () => {
    try {
      const preferencesArray = Object.entries(preferences).map(([assetId, value]) => ({
        asset_id: Number(assetId),
        value,
      }));

      await preferencesAPI.submit(Number(caseId), { preferences: preferencesArray });
      alert('Preferences submitted successfully!');
      loadCaseData();
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Failed to submit preferences');
    }
  };

  const getTotalPoints = () => {
    return Object.values(preferences).reduce((sum, val) => sum + val, 0);
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  if (!caseData) {
    return <div className="container">Case not found</div>;
  }

  return (
    <div>
      <header className="header">
        <nav className="nav">
          <h1>CREA</h1>
          <button onClick={() => navigate('/')} className="btn btn-secondary">
            Back to Dashboard
          </button>
        </nav>
      </header>

      <main id="main-content" className="container" style={{ marginTop: '2rem' }}>
        <h2>{caseData.title}</h2>

        <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem', marginBottom: '2rem' }}>
          <button
            className={`btn ${activeTab === 'overview' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('overview')}
          >
            Overview
          </button>
          <button
            className={`btn ${activeTab === 'assets' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('assets')}
          >
            Assets ({assets.length})
          </button>
          <button
            className={`btn ${activeTab === 'preferences' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('preferences')}
          >
            My Preferences
          </button>
          <button
            className={`btn ${activeTab === 'meetings' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab('meetings')}
          >
            Video Meetings
          </button>
        </div>

        {activeTab === 'overview' && (
          <div className="card">
            <h3>Case Information</h3>
            <div style={{ marginTop: '1rem' }}>
              <p><strong>Type:</strong> {caseData.case_type}</p>
              <p><strong>Status:</strong> {caseData.status}</p>
              <p><strong>Country:</strong> {caseData.country}</p>
              <p><strong>Preference Method:</strong> {caseData.preference_method}</p>
              {caseData.description && (
                <p><strong>Description:</strong> {caseData.description}</p>
              )}
            </div>

            {caseData.allocation_result && (
              <div style={{ marginTop: '2rem' }}>
                <h4>Allocation Result</h4>
                <pre>{caseData.allocation_result}</pre>
              </div>
            )}
          </div>
        )}

        {activeTab === 'assets' && (
          <div className="card">
            <h3>Assets</h3>
            <div style={{ display: 'grid', gap: '1rem', marginTop: '1rem' }}>
              {assets.map((asset) => (
                <div key={asset.id} className="card" style={{ backgroundColor: '#f8f9fa' }}>
                  <h4>{asset.name}</h4>
                  {asset.description && <p>{asset.description}</p>}
                  <p><strong>Type:</strong> {asset.asset_type}</p>
                  <p><strong>Divisible:</strong> {asset.is_divisible ? 'Yes' : 'No'}</p>
                  {asset.estimated_value && (
                    <p><strong>Estimated Value:</strong> €{asset.estimated_value.toLocaleString()}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'preferences' && (
          <div className="card">
            <h3>Express Your Preferences</h3>
            <p>
              {caseData.preference_method === 'point_allocation'
                ? `Allocate ${caseData.point_budget} points across all assets`
                : 'Rate each asset on a scale'}
            </p>

            {caseData.preference_method === 'point_allocation' && (
              <p style={{ marginTop: '1rem' }}>
                <strong>Total Points Used:</strong> {getTotalPoints()} / {caseData.point_budget}
              </p>
            )}

            <div style={{ display: 'grid', gap: '1rem', marginTop: '2rem' }}>
              {assets.map((asset) => (
                <div key={asset.id} className="card" style={{ backgroundColor: '#f8f9fa' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <h4>{asset.name}</h4>
                      <p style={{ fontSize: '0.875rem', color: '#666' }}>{asset.asset_type}</p>
                    </div>
                    <div>
                      <label htmlFor={`pref-${asset.id}`} style={{ marginRight: '0.5rem' }}>
                        {caseData.preference_method === 'point_allocation' ? 'Points:' : 'Rating:'}
                      </label>
                      <input
                        id={`pref-${asset.id}`}
                        type="number"
                        min="0"
                        max={caseData.preference_method === 'point_allocation' ? caseData.point_budget : 10}
                        value={preferences[asset.id] || 0}
                        onChange={(e) => handlePreferenceChange(asset.id, Number(e.target.value))}
                        style={{ width: '80px', padding: '0.5rem' }}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <button
              onClick={handleSubmitPreferences}
              className="btn btn-primary"
              style={{ marginTop: '2rem' }}
              disabled={
                caseData.preference_method === 'point_allocation' &&
                getTotalPoints() !== caseData.point_budget
              }
            >
              Submit Preferences
            </button>
          </div>
        )}

        {activeTab === 'meetings' && (
          <div className="card">
            <h3>Video Meetings</h3>
            <p>Schedule and join video meetings with other parties in this case.</p>
            <button className="btn btn-primary" style={{ marginTop: '1rem' }}>
              Schedule New Meeting
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

export default CaseDetail;
