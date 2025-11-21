import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { notificationsAPI } from '../services/api';

interface Notification {
  id: number;
  type: string;
  title: string;
  message: string;
  case_id?: number;
  is_read: boolean;
  created_at: string;
}

function Notifications() {
  const navigate = useNavigate();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadNotifications();
  }, []);

  const loadNotifications = async () => {
    try {
      const response = await notificationsAPI.list();
      setNotifications(response.data);
    } catch (error) {
      console.error('Failed to load notifications:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkAsRead = async (id: number) => {
    try {
      await notificationsAPI.markAsRead(id);
      loadNotifications();
    } catch (error) {
      console.error('Failed to mark notification as read:', error);
    }
  };

  const handleMarkAllAsRead = async () => {
    try {
      await notificationsAPI.markAllAsRead();
      loadNotifications();
    } catch (error) {
      console.error('Failed to mark all as read:', error);
    }
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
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
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>Notifications</h2>
          <button onClick={handleMarkAllAsRead} className="btn btn-secondary">
            Mark All as Read
          </button>
        </div>

        {notifications.length === 0 ? (
          <div className="card" style={{ marginTop: '2rem' }}>
            <p>No notifications</p>
          </div>
        ) : (
          <div style={{ display: 'grid', gap: '1rem', marginTop: '2rem' }}>
            {notifications.map((notification) => (
              <div
                key={notification.id}
                className="card"
                style={{
                  backgroundColor: notification.is_read ? '#f8f9fa' : '#e7f3ff',
                  borderLeft: notification.is_read ? 'none' : '4px solid #0066cc',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                  <div style={{ flex: 1 }}>
                    <h4>{notification.title}</h4>
                    <p style={{ marginTop: '0.5rem' }}>{notification.message}</p>
                    <p style={{ fontSize: '0.875rem', color: '#666', marginTop: '0.5rem' }}>
                      {new Date(notification.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    {!notification.is_read && (
                      <button
                        onClick={() => handleMarkAsRead(notification.id)}
                        className="btn btn-secondary"
                      >
                        Mark as Read
                      </button>
                    )}
                    {notification.case_id && (
                      <button
                        onClick={() => navigate(`/cases/${notification.case_id}`)}
                        className="btn btn-primary"
                      >
                        View Case
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export default Notifications;
