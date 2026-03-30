import axios from 'axios';
import { useAuthStore } from '../hooks/useAuth';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout();
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  register: (data: { email: string; name: string; password: string }) =>
    api.post('/auth/register', data),
  me: () => api.get('/auth/me'),
};

export const dashboardApi = {
  getMetrics: () => api.get('/dashboard/metrics'),
  getDepartment: (id: string) => api.get(`/dashboard/departments/${id}`),
  getTimePatterns: () => api.get('/dashboard/time-patterns'),
};

export const campaignApi = {
  getAll: () => api.get('/campaigns'),
  getById: (id: string) => api.get(`/campaigns/${id}`),
  create: (data: any) => api.post('/campaigns', data),
  updateStatus: (id: string, status: string) =>
    api.put(`/campaigns/${id}/status`, { status }),
  delete: (id: string) => api.delete(`/campaigns/${id}`),
  sendTest: (id: string, email: string) =>
    api.post(`/campaigns/${id}/test`, { recipient_email: email }),
};

export const templateApi = {
  getAll: () => api.get('/templates'),
  getById: (id: string) => api.get(`/templates/${id}`),
  create: (data: any) => api.post('/templates', data),
  update: (id: string, data: any) => api.put(`/templates/${id}`, data),
  delete: (id: string) => api.delete(`/templates/${id}`),
};

export const trainingApi = {
  getModules: () => api.get('/training/modules'),
  getModule: (id: string) => api.get(`/training/modules/${id}`),
  getUserProgress: (userId: string) => api.get(`/training/user/progress/${userId}`),
  getRecommended: (email: string) => api.get(`/training/user/recommended/${email}`),
  assign: (userId: string, moduleId: string) =>
    api.post('/training/assign', { userId, moduleId }),
  complete: (assignmentId: string, score: number) =>
    api.post(`/training/complete/${assignmentId}`, { score }),
};

export const userApi = {
  getAll: (departmentId?: string) =>
    api.get('/dashboard/users', { params: { departmentId } }),
};

export const departmentApi = {
  getAll: () => api.get('/dashboard/departments'),
};

export const trackingApi = {
  report: (campaignId: string, email: string) =>
    api.post('/track/report', { campaignId, email }),
  capture: (campaignId: string, email: string, fields: string[]) =>
    api.post('/track/capture', { campaignId, email, fields }),
  getRisk: (email: string) => api.get(`/track/risk/${email}`),
};

export default api;
