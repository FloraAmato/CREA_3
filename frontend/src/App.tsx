import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import CaseDetail from './pages/CaseDetail';
import CreateCase from './pages/CreateCase';
import Professionals from './pages/Professionals';
import Notifications from './pages/Notifications';
import Settings from './pages/Settings';
import AcceptInvitation from './pages/AcceptInvitation';
import './App.css';

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />;
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <div className="App">
          <a href="#main-content" className="skip-to-main">
            Skip to main content
          </a>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/accept-invitation" element={<AcceptInvitation />} />
            <Route
              path="/"
              element={
                <PrivateRoute>
                  <Dashboard />
                </PrivateRoute>
              }
            />
            <Route
              path="/cases/new"
              element={
                <PrivateRoute>
                  <CreateCase />
                </PrivateRoute>
              }
            />
            <Route
              path="/cases/:caseId"
              element={
                <PrivateRoute>
                  <CaseDetail />
                </PrivateRoute>
              }
            />
            <Route
              path="/professionals"
              element={
                <PrivateRoute>
                  <Professionals />
                </PrivateRoute>
              }
            />
            <Route
              path="/notifications"
              element={
                <PrivateRoute>
                  <Notifications />
                </PrivateRoute>
              }
            />
            <Route
              path="/settings"
              element={
                <PrivateRoute>
                  <Settings />
                </PrivateRoute>
              }
            />
          </Routes>
        </div>
      </AuthProvider>
    </Router>
  );
}

export default App;
