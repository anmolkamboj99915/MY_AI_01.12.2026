import axios from 'axios';
import { getAuthToken } from '../utils/auth';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding the auth token
api.interceptors.request.use(
  (config) => {
    const token = getAuthToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access (e.g., redirect to login)
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Blog Post API
export const BlogPostService = {
  async getAllPosts() {
    const response = await api.get('/posts/');
    return response.data;
  },

  async getPostById(id) {
    const response = await api.get(`/posts/${id}/`);
    return response.data;
  },

  async createPost(postData) {
    const response = await api.post('/posts/', postData);
    return response.data;
  },

  async updatePost(id, postData) {
    const response = await api.put(`/posts/${id}/`, postData);
    return response.data;
  },

  async deletePost(id) {
    const response = await api.delete(`/posts/${id}/`);
    return response.data;
  },
};

// Authentication API
export const AuthService = {
  async login(credentials) {
    const response = await api.post('/auth/login/', credentials);
    return response.data;
  },

  async register(userData) {
    const response = await api.post('/auth/register/', userData);
    return response.data;
  },

  async refreshToken() {
    const response = await api.post('/auth/refresh/');
    return response.data;
  },

  async logout() {
    const response = await api.post('/auth/logout/');
    return response.data;
  },

  async getCurrentUser() {
    const response = await api.get('/auth/me/');
    return response.data;
  },
};

// Comment API
export const CommentService = {
  async getCommentsForPost(postId) {
    const response = await api.get(`/posts/${postId}/comments/`);
    return response.data;
  },

  async createComment(postId, commentData) {
    const response = await api.post(`/posts/${postId}/comments/`, commentData);
    return response.data;
  },

  async updateComment(postId, commentId, commentData) {
    const response = await api.put(`/posts/${postId}/comments/${commentId}/`, commentData);
    return response.data;
  },

  async deleteComment(postId, commentId) {
    const response = await api.delete(`/posts/${postId}/comments/${commentId}/`);
    return response.data;
  },
};

// Export the configured axios instance for direct use if needed
export default api;