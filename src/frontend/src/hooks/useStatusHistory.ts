/**
 * Hook для получения истории статусов с автоматическим обновлением
 */
import { useState, useEffect, useCallback } from 'react';
import { statusApi, StatusPoint } from '../services/api';

interface UseStatusHistoryReturn {
  data: StatusPoint[];
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
}

/**
 * Hook для работы с историей статусов
 * 
 * @param hours - Количество часов истории (по умолчанию 24)
 * @param autoRefresh - Автоматическое обновление (по умолчанию true)
 * @param refreshInterval - Интервал обновления в миллисекундах (по умолчанию 30000)
 */
export function useStatusHistory(
  hours: number = 24,
  autoRefresh: boolean = true,
  refreshInterval: number = 30000
): UseStatusHistoryReturn {
  const [data, setData] = useState<StatusPoint[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    try {
      setError(null);
      const response = await statusApi.getHistory(hours);
      setData(response.data);
    } catch (err: any) {
      setError(err.message || 'Ошибка загрузки данных');
      console.error('Failed to fetch status history:', err);
    } finally {
      setLoading(false);
    }
  }, [hours]);

  useEffect(() => {
    // Первоначальная загрузка
    fetchData();

    // Автоматическое обновление
    if (autoRefresh) {
      const interval = setInterval(fetchData, refreshInterval);
      return () => clearInterval(interval);
    }
  }, [fetchData, autoRefresh, refreshInterval]);

  return {
    data,
    loading,
    error,
    refresh: fetchData,
  };
}
