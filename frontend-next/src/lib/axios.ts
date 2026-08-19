import axios from 'axios';

export const getApiBaseUrl = () => {
  if (typeof window !== 'undefined') {
    const hostname = window.location.hostname || 'localhost';
    // Si estamos en desarrollo local o en la red local WiFi
    if (hostname === 'localhost' || hostname === '127.0.0.1' || hostname.startsWith('192.168.') || hostname.startsWith('10.') || hostname.startsWith('172.')) {
      return `http://${hostname}:8000/api`;
    }
  }
  // En producción (Vercel / Cloud)
  return process.env.NEXT_PUBLIC_API_URL || 'https://minera-los-caballos-inventario.onrender.com/api';
};

export const apiClient = axios.create({
  timeout: 60000, // 60 segundos para permitir el arranque en frío (spin-up) de Render
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request Interceptor: Dynamic baseURL and JWT Injection
apiClient.interceptors.request.use(
  (config) => {
    config.baseURL = getApiBaseUrl();
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('minera_token');
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`;
      }
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response Interceptor: Global 401 & error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('minera_token');
      window.dispatchEvent(new Event('auth-unauthorized'));
    }
    const message = error.response?.data?.detail || error.message || 'Error de conexión con el servidor';
    return Promise.reject(new Error(message));
  }
);

export default apiClient;
