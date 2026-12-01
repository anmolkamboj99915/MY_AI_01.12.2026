import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api';

const authService = {
  async login(credentials) {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/login/`, credentials);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async register(userData) {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/register/`, userData);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async logout() {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/logout/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async getCurrentUser() {
    try {
      const response = await axios.get(`${API_BASE_URL}/auth/user/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  async refreshToken() {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/refresh/`);
      return response.data;
    } catch (error) {
      throw error.response?.data || error.message;
    }
  },

  setAuthToken(token) {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    } else {
      delete axios.defaults.headers.common['Authorization'];
    }
  },

  getAuthToken() {
    return localStorage.getItem('access_token');
  },

  saveAuthToken(token) {
    localStorage.setItem('access_token', token);
  },

  clearAuthToken() {
    localStorage.removeItem('access_token');
  }
};

export default authService;