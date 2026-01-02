/**
 * Централизованный API клиент для Telegram Mini App
 */
import axios, { AxiosInstance, AxiosError } from 'axios';
import { retrieveLaunchParams } from '@telegram-apps/sdk-react';

// Типы данных
export interface StatusPoint {
  timestamp: string;
  is_online: boolean;
}

export interface LocationPoint {
  latitude: number;
  longitude: number;
  timestamp: string;
  is_live: boolean;
}

export interface Watchpoint {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
  last_status: string;
}

export interface AppConfig {
  target_user_id: string;
  check_interval: number;
}

// Получаем API URL из переменных окружения
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Создаем экземпляр axios с базовой конфигурацией
 */
const api: AxiosInstance = axios.create({
  baseURL: API_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Interceptor для добавления initData в заголовки
 */
api.interceptors.request.use(
  (config) => {
    try {
      // Используем официальный метод SDK для получения сырых параметров запуска
      const { initDataRaw } = retrieveLaunchParams();

      if (initDataRaw) {
        config.headers.Authorization = `tma ${initDataRaw}`;
      } else {
        console.warn('Telegram initDataRaw not available in launch params');
      }
    } catch (err) {
      // Fallback на случай, если SDK еще не инициализирован или мы вне TWA
      console.warn('Failed to retrieve launch params:', err);

      // Последняя попытка: прямой доступ к объекту Telegram
      // @ts-ignore
      const initData = window.Telegram?.WebApp?.initData;
      if (initData) {
        config.headers.Authorization = `tma ${initData}`;
      }
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

/**
 * Interceptor для обработки ошибок ответов
 */
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    // Обработка различных типов ошибок
    if (!error.response) {
      // Нет ответа от сервера (сеть, таймаут)
      error.message = 'Проблемы с подключением к серверу';
    } else {
      switch (error.response.status) {
        case 401:
          error.message = 'Неавторизован. Проверьте подключение к Telegram';
          break;
        case 403:
          error.message = 'Доступ запрещен';
          break;
        case 404:
          error.message = 'Ресурс не найден';
          break;
        case 500:
        case 502:
        case 503:
          error.message = 'Ошибка сервера. Попробуйте позже';
          break;
        default:
          error.message = (error.response.data as { detail?: string })?.detail || error.message || 'Неизвестная ошибка';
      }
    }

    console.error('API Error:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      message: error.message,
    });

    return Promise.reject(error);
  }
);

/**
 * API методы для работы со статусами
 */
export const statusApi = {
  /**
   * Получить историю статусов
   */
  getHistory: (hours: number = 24): Promise<{ data: StatusPoint[] }> =>
    api.get('/api/history', { params: { hours } }),

  /**
   * Получить историю локаций
   */
  getLocations: (userId: number, hours: number = 24): Promise<{ data: LocationPoint[] }> =>
    api.get('/api/locations', {
      params: { user_id: userId, hours }
    }),

  /**
   * Получить точки наблюдения
   */
  getWatchpoints: (): Promise<{ data: Watchpoint[] }> =>
    api.get('/api/watchpoints'),

  auth: {
    getStatus: (): Promise<{ data: { connected: boolean } }> =>
      api.get('/api/auth/status'),
    sendCode: (phone: string): Promise<{ data: { phone_code_hash: string } }> =>
      api.post('/api/auth/send-code', { phone }),
    verifyCode: (phone: string, code: string, phone_code_hash: string): Promise<{ data: { success: boolean } }> =>
      api.post('/api/auth/verify-code', { phone, code, phone_code_hash })
  },
  /**
   * Получить конфигурацию приложения
   */
  getConfig: (): Promise<{ data: AppConfig }> =>
    api.get('/api/config'),
};

export default api;
