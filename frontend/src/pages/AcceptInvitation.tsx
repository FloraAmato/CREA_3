import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { invitationsAPI } from '../services/api';

function AcceptInvitation() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { isAuthenticated } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const token = searchParams.get('token');

  useEffect(() => {
    if (!token) {
      setError('Invalid invitation link');
      return;
    }

    if (isAuthenticated) {
      handleAcceptInvitation();
    }
  }, [token, isAuthenticated]);

  const handleAcceptInvitation = async () => {
    if (!token) return;

    setLoading(true);
    setError('');

    try {
      const response = await invitationsAPI.accept(token);
      setSuccess(true);
      setTimeout(() => {
        navigate(`/cases/${response.data.case_id}`);
      }, 2000);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to accept invitation');
    } finally {
      setLoading(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="container" style={{ maxWidth: '500px', marginTop: '50px' }}>
        <div className="card">
          <h2>Accept Case Invitation</h2>
          <p>Please log in or register to accept this invitation.</p>
          <div style={{ display: 'flex', gap: '1rem', marginTop: '2rem' }}>
            <button onClick={() => navigate('/login')} className="btn btn-primary">
              Login
            </button>
            <button onClick={() => navigate('/register')} className="btn btn-secondary">
              Register
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container" style={{ maxWidth: '500px', marginTop: '50px' }}>
      <div className="card">
        <h2>Accept Case Invitation</h2>

        {loading && <p>Processing invitation...</p>}

        {error && <div className="error" role="alert">{error}</div>}

        {success && (
          <div className="success" role="status">
            <p>Invitation accepted successfully!</p>
            <p>Redirecting to case...</p>
          </div>
        )}

        {!loading && !success && !error && (
          <button onClick={handleAcceptInvitation} className="btn btn-primary">
            Accept Invitation
          </button>
        )}
      </div>
    </div>
  );
}

export default AcceptInvitation;
