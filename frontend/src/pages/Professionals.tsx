import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { professionalsAPI } from '../services/api';

interface Professional {
  id: number;
  full_name: string;
  professional_type: string;
  email: string;
  phone?: string;
  website?: string;
  country: string;
  city: string;
  specialties?: string;
  bio?: string;
}

function Professionals() {
  const navigate = useNavigate();
  const [professionals, setProfessionals] = useState<Professional[]>([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    country: '',
    city: '',
    professional_type: '',
    specialty: '',
  });

  const handleFilterChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFilters({
      ...filters,
      [e.target.name]: e.target.value,
    });
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await professionalsAPI.search(filters);
      setProfessionals(response.data);
    } catch (error) {
      console.error('Failed to search professionals:', error);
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

      <main id="main-content" className="container" style={{ marginTop: '2rem' }}>
        <h2>Find Legal Professionals</h2>
        <p>Search for lawyers and mediators in your area</p>

        <div className="card" style={{ marginTop: '2rem' }}>
          <h3>Search Filters</h3>
          <form onSubmit={handleSearch}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
              <div className="form-group">
                <label htmlFor="country">Country</label>
                <select
                  id="country"
                  name="country"
                  value={filters.country}
                  onChange={handleFilterChange}
                >
                  <option value="">All Countries</option>
                  <option value="IT">Italy</option>
                  <option value="ES">Spain</option>
                  <option value="FR">France</option>
                  <option value="DE">Germany</option>
                  <option value="BE">Belgium</option>
                  <option value="NL">Netherlands</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="city">City</label>
                <input
                  id="city"
                  name="city"
                  type="text"
                  value={filters.city}
                  onChange={handleFilterChange}
                  placeholder="Enter city name"
                />
              </div>

              <div className="form-group">
                <label htmlFor="professional_type">Type</label>
                <select
                  id="professional_type"
                  name="professional_type"
                  value={filters.professional_type}
                  onChange={handleFilterChange}
                >
                  <option value="">All Types</option>
                  <option value="lawyer">Lawyer</option>
                  <option value="mediator">Mediator</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="specialty">Specialty</label>
                <input
                  id="specialty"
                  name="specialty"
                  type="text"
                  value={filters.specialty}
                  onChange={handleFilterChange}
                  placeholder="e.g., inheritance_law"
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Searching...' : 'Search'}
            </button>
          </form>
        </div>

        {professionals.length > 0 && (
          <div style={{ marginTop: '2rem' }}>
            <h3>Search Results ({professionals.length})</h3>
            <div style={{ display: 'grid', gap: '1rem', marginTop: '1rem' }}>
              {professionals.map((prof) => (
                <div key={prof.id} className="card">
                  <h4>{prof.full_name}</h4>
                  <p><strong>Type:</strong> {prof.professional_type}</p>
                  <p><strong>Location:</strong> {prof.city}, {prof.country}</p>
                  {prof.specialties && <p><strong>Specialties:</strong> {prof.specialties}</p>}
                  {prof.bio && <p style={{ marginTop: '1rem' }}>{prof.bio}</p>}
                  <div style={{ marginTop: '1rem', display: 'flex', gap: '1rem' }}>
                    {prof.email && (
                      <a href={`mailto:${prof.email}`} className="btn btn-secondary">
                        Email
                      </a>
                    )}
                    {prof.website && (
                      <a href={prof.website} target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
                        Website
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default Professionals;
