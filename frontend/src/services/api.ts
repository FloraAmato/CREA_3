import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// Auth API
export const authAPI = {
  register: (data: any) => api.post('/api/auth/register', data),
  login: (username: string, password: string) =>
    api.post('/api/auth/login', new URLSearchParams({ username, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),
  getCurrentUser: () => api.get('/api/users/me'),
};

// Cases API
export const casesAPI = {
  list: () => api.get('/api/cases/'),
  create: (data: any) => api.post('/api/cases/', data),
  get: (id: number) => api.get(`/api/cases/${id}`),
  update: (id: number, data: any) => api.put(`/api/cases/${id}`, data),
  delete: (id: number) => api.delete(`/api/cases/${id}`),
  computeAllocation: (id: number) => api.post(`/api/cases/${id}/compute-allocation`),
  getParties: (id: number) => api.get(`/api/cases/${id}/parties`),
};

// Assets API
export const assetsAPI = {
  list: (caseId: number) => api.get(`/api/assets/case/${caseId}`),
  create: (data: any) => api.post('/api/assets/', data),
  update: (id: number, data: any) => api.put(`/api/assets/${id}`, data),
  delete: (id: number) => api.delete(`/api/assets/${id}`),
};

// Preferences API
export const preferencesAPI = {
  getMyPreferences: (caseId: number) => api.get(`/api/preferences/case/${caseId}/my-preferences`),
  submit: (caseId: number, preferences: any) =>
    api.post(`/api/preferences/case/${caseId}/submit`, preferences),
  clear: (caseId: number) => api.delete(`/api/preferences/case/${caseId}`),
};

// Invitations API
export const invitationsAPI = {
  create: (data: any) => api.post('/api/parties/invitations', data),
  accept: (token: string) => api.post('/api/parties/invitations/accept', { token }),
  list: (caseId: number) => api.get(`/api/parties/invitations/case/${caseId}`),
  cancel: (id: number) => api.delete(`/api/parties/invitations/${id}`),
};

// Professionals API
export const professionalsAPI = {
  search: (params: any) => api.get('/api/professionals/', { params }),
  get: (id: number) => api.get(`/api/professionals/${id}`),
};

// Meetings API
export const meetingsAPI = {
  list: (caseId: number) => api.get(`/api/meetings/case/${caseId}`),
  create: (data: any) => api.post('/api/meetings/', data),
  get: (id: number) => api.get(`/api/meetings/${id}`),
  update: (id: number, data: any) => api.put(`/api/meetings/${id}`, data),
  join: (id: number) => api.post(`/api/meetings/${id}/join`),
  leave: (id: number) => api.post(`/api/meetings/${id}/leave`),
  updateResponse: (id: number, response: string) =>
    api.put(`/api/meetings/${id}/response`, { response }),
};

// Notifications API
export const notificationsAPI = {
  list: (unreadOnly?: boolean) =>
    api.get('/api/notifications/', { params: { unread_only: unreadOnly } }),
  markAsRead: (id: number) => api.put(`/api/notifications/${id}/read`),
  markAllAsRead: () => api.put('/api/notifications/mark-all-read'),
  delete: (id: number) => api.delete(`/api/notifications/${id}`),
};

// User API
export const userAPI = {
  getMe: () => api.get('/api/users/me'),
  update: (data: any) => api.put('/api/users/me', data),
  getAccessibilitySettings: () => api.get('/api/users/me/accessibility'),
  updateAccessibilitySettings: (data: any) => api.put('/api/users/me/accessibility', data),
};
