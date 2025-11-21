import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { casesAPI } from '../services/api';

function CreateCase() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    case_type: 'inheritance',
    country: 'IT',
    language: 'en',
    has_minors: false,
    estimated_total_value: '',
    preference_method: 'point_allocation',
    point_budget: 100,
    rating_scale_min: 1,
    rating_scale_max: 5,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const value = e.target.type === 'checkbox' ? (e.target as HTMLInputElement).checked : e.target.value;
    setFormData({
      ...formData,
      [e.target.name]: value,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const payload = {
        ...formData,
        estimated_total_value: formData.estimated_total_value ? parseFloat(formData.estimated_total_value) : null,
      };

      const response = await casesAPI.create(payload);
      navigate(`/cases/${response.data.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create case');
    } finally {
      setLoading(false);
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
        <div className="card">
          <h2>Create New Case</h2>
          <p>Fill in the details below to create a new dispute case</p>

          <form onSubmit={handleSubmit} style={{ marginTop: '2rem' }}>
            <div className="form-group">
              <label htmlFor="title">Case Title *</label>
              <input
                id="title"
                name="title"
                type="text"
                value={formData.title}
                onChange={handleChange}
                required
                placeholder="e.g., Estate of John Doe"
              />
            </div>

            <div className="form-group">
              <label htmlFor="description">Description</label>
              <textarea
                id="description"
                name="description"
                value={formData.description}
                onChange={handleChange}
                rows={4}
                placeholder="Provide a brief description of the case..."
              />
            </div>

            <div className="form-group">
              <label htmlFor="case_type">Case Type *</label>
              <select
                id="case_type"
                name="case_type"
                value={formData.case_type}
                onChange={handleChange}
                required
              >
                <option value="inheritance">Inheritance</option>
                <option value="separation">Separation</option>
                <option value="divorce">Divorce</option>
                <option value="other">Other</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="country">Country/Jurisdiction *</label>
              <select
                id="country"
                name="country"
                value={formData.country}
                onChange={handleChange}
                required
              >
                <option value="IT">Italy</option>
                <option value="ES">Spain</option>
                <option value="FR">France</option>
                <option value="DE">Germany</option>
                <option value="BE">Belgium</option>
                <option value="NL">Netherlands</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="language">Language *</label>
              <select
                id="language"
                name="language"
                value={formData.language}
                onChange={handleChange}
                required
              >
                <option value="en">English</option>
                <option value="it">Italiano</option>
                <option value="es">Español</option>
                <option value="fr">Français</option>
                <option value="de">Deutsch</option>
                <option value="nl">Nederlands</option>
              </select>
            </div>

            <div className="form-group">
              <label>
                <input
                  type="checkbox"
                  name="has_minors"
                  checked={formData.has_minors}
                  onChange={handleChange}
                  style={{ marginRight: '0.5rem' }}
                />
                Case involves minors
              </label>
            </div>

            <div className="form-group">
              <label htmlFor="estimated_total_value">Estimated Total Value (€)</label>
              <input
                id="estimated_total_value"
                name="estimated_total_value"
                type="number"
                value={formData.estimated_total_value}
                onChange={handleChange}
                placeholder="Optional"
              />
            </div>

            <div className="form-group">
              <label htmlFor="preference_method">Preference Expression Method *</label>
              <select
                id="preference_method"
                name="preference_method"
                value={formData.preference_method}
                onChange={handleChange}
                required
              >
                <option value="point_allocation">Point Allocation</option>
                <option value="rating_scale">Rating Scale</option>
              </select>
            </div>

            {formData.preference_method === 'point_allocation' && (
              <div className="form-group">
                <label htmlFor="point_budget">Point Budget *</label>
                <input
                  id="point_budget"
                  name="point_budget"
                  type="number"
                  value={formData.point_budget}
                  onChange={handleChange}
                  required
                  min="1"
                />
              </div>
            )}

            {formData.preference_method === 'rating_scale' && (
              <>
                <div className="form-group">
                  <label htmlFor="rating_scale_min">Rating Scale Minimum *</label>
                  <input
                    id="rating_scale_min"
                    name="rating_scale_min"
                    type="number"
                    value={formData.rating_scale_min}
                    onChange={handleChange}
                    required
                  />
                </div>
                <div className="form-group">
                  <label htmlFor="rating_scale_max">Rating Scale Maximum *</label>
                  <input
                    id="rating_scale_max"
                    name="rating_scale_max"
                    type="number"
                    value={formData.rating_scale_max}
                    onChange={handleChange}
                    required
                  />
                </div>
              </>
            )}

            {error && <div className="error" role="alert">{error}</div>}

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Creating Case...' : 'Create Case'}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

export default CreateCase;
