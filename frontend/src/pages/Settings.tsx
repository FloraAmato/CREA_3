import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useAccessibility } from '../contexts/AccessibilityContext';
import { userAPI } from '../services/api';

function Settings() {
  const navigate = useNavigate();
  const { user, refreshUser } = useAuth();
  const { settings: accessibilitySettings, updateSettings } = useAccessibility();
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const handleAccessibilityChange = async (setting: string, value: any) => {
    try {
      await updateSettings({ [setting]: value });
      setSuccess('Settings updated successfully');
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError('Failed to update settings');
      setTimeout(() => setError(''), 3000);
    }
  };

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

      <main id="main-content" className="container" style={{ marginTop: '2rem', maxWidth: '800px' }}>
        <h2>Settings</h2>

        <div className="card" style={{ marginTop: '2rem' }}>
          <h3>Profile Information</h3>
          <div style={{ marginTop: '1rem' }}>
            <p><strong>Name:</strong> {user?.full_name}</p>
            <p><strong>Email:</strong> {user?.email}</p>
            <p><strong>Country:</strong> {user?.country}</p>
            <p><strong>Language:</strong> {user?.preferred_language}</p>
          </div>
        </div>

        <div className="card" style={{ marginTop: '2rem' }}>
          <h3>Accessibility Settings</h3>
          {success && <div className="success" role="status">{success}</div>}
          {error && <div className="error" role="alert">{error}</div>}

          <div style={{ marginTop: '1rem' }}>
            <div className="form-group">
              <label>
                <input
                  type="checkbox"
                  checked={accessibilitySettings.high_contrast_mode}
                  onChange={(e) => handleAccessibilityChange('high_contrast_mode', e.target.checked)}
                  style={{ marginRight: '0.5rem' }}
                />
                Enable High Contrast Mode
              </label>
              <p style={{ fontSize: '0.875rem', color: '#666', marginTop: '0.25rem' }}>
                Increases contrast for better visibility
              </p>
            </div>

            <div className="form-group">
              <label htmlFor="text_size">Text Size</label>
              <select
                id="text_size"
                value={accessibilitySettings.text_size}
                onChange={(e) => handleAccessibilityChange('text_size', e.target.value)}
              >
                <option value="small">Small</option>
                <option value="medium">Medium</option>
                <option value="large">Large</option>
                <option value="extra-large">Extra Large</option>
              </select>
            </div>

            <div className="form-group">
              <label>
                <input
                  type="checkbox"
                  checked={accessibilitySettings.dyslexia_friendly_mode}
                  onChange={(e) => handleAccessibilityChange('dyslexia_friendly_mode', e.target.checked)}
                  style={{ marginRight: '0.5rem' }}
                />
                Enable Dyslexia-Friendly Mode
              </label>
              <p style={{ fontSize: '0.875rem', color: '#666', marginTop: '0.25rem' }}>
                Uses a more readable font with increased spacing
              </p>
            </div>

            <div className="form-group">
              <label>
                <input
                  type="checkbox"
                  checked={accessibilitySettings.screen_reader_mode}
                  onChange={(e) => handleAccessibilityChange('screen_reader_mode', e.target.checked)}
                  style={{ marginRight: '0.5rem' }}
                />
                Screen Reader Mode
              </label>
              <p style={{ fontSize: '0.875rem', color: '#666', marginTop: '0.25rem' }}>
                Optimizes the interface for screen readers
              </p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default Settings;
