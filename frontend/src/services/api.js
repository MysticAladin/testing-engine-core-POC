import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (email, password) => api.post('/api/auth/register', { email, password }),
  login: (email, password) => api.post('/api/auth/login', { email, password }),
};

// Users API
export const usersAPI = {
  list: () => api.get('/api/users'),
  get: (id) => api.get(`/api/users/${id}`),
};

// Events API
export const eventsAPI = {
  list: () => api.get('/api/events'),
  get: (id) => api.get(`/api/events/${id}`),
  create: (data) => api.post('/api/events', data),
};

// Enrollments API
export const enrollmentsAPI = {
  list: () => api.get('/api/enrollments'),
  create: (eventId) => api.post('/api/enrollments', { event_id: eventId }),
  approve: (id) => api.patch(`/api/enrollments/${id}/approve`),
  reject: (id) => api.patch(`/api/enrollments/${id}/reject`),
};

export default api;
