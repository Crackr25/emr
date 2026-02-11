/**
 * Strict TypeScript API Configuration with Axios
 * Automatically attaches Authorization header with JWT token from localStorage
 */
import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';

// ============================================================================
// Type Definitions
// ============================================================================

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface User {
  id: number;
  email: string;
  role: 'admin' | 'doctor' | 'nurse';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ICD10Code {
  code: string;
  description: string;
  relevance: 'High' | 'Medium' | 'Low';
}

export interface PDFAnalysisResponse {
  filename: string;
  page_count: number;
  extracted_text_length: number;
  icd10_codes: ICD10Code[];
  analysis_summary: string | null;
}

export interface APIError {
  detail: string;
}

// ============================================================================
// Axios Instance Configuration
// ============================================================================

const api: AxiosInstance = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - automatically attach token to every request
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig): InternalAxiosRequestConfig => {
    const token = localStorage.getItem('token');
    
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error: AxiosError): Promise<AxiosError> => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle common errors
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError<APIError>): Promise<AxiosError> => {
    // Handle 401 Unauthorized - token expired or invalid
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    
    return Promise.reject(error);
  }
);

// ============================================================================
// Authentication API
// ============================================================================

export const authAPI = {
  /**
   * Login user and get JWT token
   */
  login: async (email: string, password: string): Promise<AuthResponse> => {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);
    
    const response = await api.post<AuthResponse>('/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    
    return response.data;
  },
  
  /**
   * Get current user information
   */
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/users/me');
    return response.data;
  },
  
  /**
   * Logout user (client-side only)
   */
  logout: (): void => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/login';
  },
};

// ============================================================================
// PDF Analysis API
// ============================================================================

export const pdfAPI = {
  /**
   * Analyze PDF and extract ICD-10 codes
   */
  analyzePDF: async (file: File): Promise<PDFAnalysisResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post<PDFAnalysisResponse>('/analyze-pdf', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },
};

// ============================================================================
// Storage Utilities
// ============================================================================

export const storage = {
  /**
   * Save token to localStorage
   */
  setToken: (token: string): void => {
    localStorage.setItem('token', token);
  },
  
  /**
   * Get token from localStorage
   */
  getToken: (): string | null => {
    return localStorage.getItem('token');
  },
  
  /**
   * Save user data to localStorage
   */
  setUser: (user: User): void => {
    localStorage.setItem('user', JSON.stringify(user));
  },
  
  /**
   * Get user data from localStorage
   */
  getUser: (): User | null => {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
  },
  
  /**
   * Check if user is authenticated
   */
  isAuthenticated: (): boolean => {
    return !!localStorage.getItem('token');
  },
  
  /**
   * Clear all authentication data
   */
  clear: (): void => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  },
};

export default api;
