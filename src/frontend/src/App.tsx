import {
    useLaunchParams,
    useSignal,
    themeParams,
    viewport,
    expandViewport,
    initDataUser
} from '@telegram-apps/sdk-react';
import { useEffect, useState } from 'react';
import { statusApi, StatusPoint } from './services/api';
import { Activity, MapPin, Settings, Bell } from 'lucide-react';
import { TelegramAuth } from './components/TelegramAuth';

function App() {
    const lp = useLaunchParams();
    const user = useSignal(initDataUser);
    const tp = useSignal(themeParams.state);
    const vp = useSignal(viewport.state);
    const [history, setHistory] = useState<StatusPoint[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        // Mount Telegram components
        if (!viewport.isMounted()) {
            viewport.mount().then(() => {
                if (expandViewport.isAvailable()) {
                    expandViewport();
                }
            });
        }

        if (!themeParams.isMounted()) {
            themeParams.mount();
        }
    }, []);

    const fetchHistory = () => {
        setLoading(true);
        setError(null);
        statusApi.getHistory(24)
            .then(res => {
                setHistory(res.data);
                setLoading(false);
            })
            .catch(err => {
                console.error('API Error:', err);
                setError(err.message || 'Ошибка загрузки данных');
                setLoading(false);
            });
    };

    useEffect(() => {
        fetchHistory();
    }, []);

    return (
        <div className="min-h-screen p-4 pb-24" style={{
            backgroundColor: tp?.backgroundColor || '#0a0a0a',
            color: tp?.textColor || '#ffffff'
        }}>
            <header className="mb-6">
                <h1 className="text-2xl font-bold flex items-center gap-2">
                    <Bell className="text-green-500" /> TG-Pulse
                </h1>
                <p className="opacity-60 text-sm">Мониторинг {user?.firstName || 'пользователя'}</p>
            </header>

            <div className="mb-6">
                <TelegramAuth onSuccess={fetchHistory} />
            </div>

            <div className="grid grid-cols-1 gap-4">
                {/* Status Card */}
                <div className="p-4 rounded-2xl bg-zinc-900/50 border border-zinc-800 backdrop-blur-md">
                    <div className="flex justify-between items-start mb-4">
                        <div>
                            <p className="text-xs uppercase tracking-wider opacity-50 mb-1">Текущий статус</p>
                            <h2 className="text-xl font-semibold flex items-center gap-2">
                                <div className={`w-2 h-2 rounded-full ${history.length > 0 && history[history.length - 1].is_online ? 'bg-green-500 shadow-[0_0_10px_#22c55e]' : 'bg-red-500 shadow-[0_0_10px_#ef4444]'}`} />
                                {history.length > 0 ? (history[history.length - 1].is_online ? 'Онлайн' : 'Оффлайн') : 'Нет данных'}
                            </h2>
                        </div>
                        <Activity className="opacity-20" size={32} />
                    </div>
                    {loading ? (
                        <div className="h-2 w-full bg-zinc-800 rounded-full animate-pulse" />
                    ) : (
                        <>
                            <div className="h-2 w-full bg-zinc-800 rounded-full overflow-hidden">
                                <div
                                    className="h-full bg-green-500"
                                    style={{ width: `${history.length > 0 ? Math.round((history.filter(h => h.is_online).length / history.length) * 100) : 0}%` }}
                                />
                            </div>
                            <p className="text-[10px] mt-2 opacity-40">
                                Активность за последние 24 часа: {history.length > 0 ? Math.round((history.filter(h => h.is_online).length / history.length) * 100) : 0}%
                            </p>
                        </>
                    )}
                </div>

                {/* Navigation Grid */}
                <div className="grid grid-cols-2 gap-4">
                    <button className="p-4 rounded-xl bg-zinc-900 border border-zinc-800 flex flex-col items-center gap-2 active:scale-95 transition-transform">
                        <MapPin size={24} className="text-blue-500" />
                        <span className="text-sm font-medium">Карта</span>
                    </button>
                    <button className="p-4 rounded-xl bg-zinc-900 border border-zinc-800 flex flex-col items-center gap-2 active:scale-95 transition-transform">
                        <Settings size={24} className="text-zinc-400" />
                        <span className="text-sm font-medium">Настройки</span>
                    </button>
                </div>

                {/* Recent Activity List */}
                <div className="mt-4">
                    <h3 className="text-sm font-semibold mb-3 opacity-50 uppercase tracking-tight">Последние события (История: {history.length})</h3>
                    <div className="space-y-2">
                        {loading ? (
                            <div className="text-center py-4 opacity-40 text-sm">Загрузка истории...</div>
                        ) : history.length === 0 ? (
                            <div className="text-center py-4 opacity-40 text-sm">История пуста. Воркер еще не собрал данные.</div>
                        ) : (
                            history.slice(-10).reverse().map((item, i) => (
                                <div key={i} className="flex items-center justify-between p-3 bg-zinc-900/30 rounded-lg border border-zinc-800/50">
                                    <div className="flex items-center gap-3">
                                        <div className={`w-1.5 h-1.5 rounded-full ${!item.is_online ? 'bg-red-500' : 'bg-green-500'}`} />
                                        <span className="text-sm">{item.is_online ? 'Зашел в сеть' : 'Вышел из сети'}</span>
                                    </div>
                                    <span className="text-xs opacity-40">
                                        {new Date(item.timestamp).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}
                                    </span>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>

            {/* TWA Navigation Bar Mockup */}
            <nav className="fixed bottom-0 left-0 right-0 p-4 bg-zinc-950/80 backdrop-blur-xl border-t border-zinc-800 flex justify-around">
                <Activity className="text-green-500" />
                <MapPin className="opacity-40" />
                <Settings className="opacity-40" />
            </nav>
        </div>
    );
}

export default App;
