import React, { useState, useEffect } from 'react';
import { statusApi } from '../services/api';
import { Phone, KeyRound, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';

interface TelegramAuthProps {
    onSuccess: () => void;
}

export const TelegramAuth: React.FC<TelegramAuthProps> = ({ onSuccess }) => {
    const [step, setStep] = useState<'status' | 'phone' | 'code' | 'success'>('status');
    const [isConnected, setIsConnected] = useState(false);
    const [phone, setPhone] = useState('');
    const [code, setCode] = useState('');
    const [phoneCodeHash, setPhoneCodeHash] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        checkStatus();
    }, []);

    const checkStatus = async () => {
        setLoading(true);
        try {
            const res = await statusApi.auth.getStatus();
            setIsConnected(res.data.connected);
            if (res.data.connected) {
                setStep('success');
            } else {
                setStep('phone');
            }
        } catch (err) {
            console.error('Status check error:', err);
            setStep('phone');
        } finally {
            setLoading(false);
        }
    };

    const handleSendCode = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        try {
            const res = await statusApi.auth.sendCode(phone);
            setPhoneCodeHash(res.data.phone_code_hash);
            setStep('code');
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Ошибка отправки кода. Проверьте номер.');
        } finally {
            setLoading(false);
        }
    };

    const handleVerifyCode = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);
        setError(null);
        try {
            await statusApi.auth.verifyCode(phone, code, phoneCodeHash);
            setStep('success');
            onSuccess();
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Неверный код или ошибка сервера.');
        } finally {
            setLoading(false);
        }
    };

    if (loading && step === 'status') {
        return (
            <div className="flex items-center justify-center p-8">
                <Loader2 className="animate-spin text-blue-500" size={32} />
            </div>
        );
    }

    return (
        <div className="p-4 rounded-2xl bg-zinc-900/50 border border-zinc-800 backdrop-blur-md">
            <div className="flex items-center gap-3 mb-4">
                <div className={`p-2 rounded-lg ${isConnected || step === 'success' ? 'bg-green-500/10' : 'bg-blue-500/10'}`}>
                    {isConnected || step === 'success' ? (
                        <CheckCircle2 className="text-green-500" size={20} />
                    ) : (
                        <Phone className="text-blue-500" size={20} />
                    )}
                </div>
                <div>
                    <h3 className="text-sm font-semibold">Аккаунт Telegram</h3>
                    <p className="text-xs opacity-50">
                        {isConnected || step === 'success' ? 'Подключено для мониторинга' : 'Нужен вход для работы монитора'}
                    </p>
                </div>
            </div>

            {step === 'phone' && (
                <form onSubmit={handleSendCode} className="space-y-3">
                    <div className="relative">
                        <input
                            type="tel"
                            placeholder="+79991234567"
                            value={phone}
                            onChange={(e) => setPhone(e.target.value)}
                            className="w-full bg-zinc-950 border border-zinc-800 rounded-xl p-3 pl-4 text-sm focus:outline-none focus:border-blue-500 transition-colors"
                            required
                        />
                    </div>
                    {error && (
                        <div className="flex items-center gap-2 text-red-500 text-xs mt-1">
                            <AlertCircle size={14} />
                            {error}
                        </div>
                    )}
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-3 rounded-xl text-sm transition-all disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {loading ? <Loader2 className="animate-spin" size={16} /> : 'Получить код'}
                    </button>
                </form>
            )}

            {step === 'code' && (
                <form onSubmit={handleVerifyCode} className="space-y-3">
                    <div className="flex items-center gap-2 mb-2 text-xs opacity-60">
                        <CheckCircle2 size={12} className="text-green-500" />
                        Код отправлен на {phone}
                    </div>
                    <div className="relative">
                        <KeyRound className="absolute left-3 top-1/2 -translate-y-1/2 opacity-30" size={18} />
                        <input
                            type="text"
                            placeholder="Код из Telegram"
                            value={code}
                            onChange={(e) => setCode(e.target.value)}
                            className="w-full bg-zinc-950 border border-zinc-800 rounded-xl p-3 pl-10 text-sm focus:outline-none focus:border-blue-500 transition-colors"
                            required
                        />
                    </div>
                    {error && (
                        <div className="flex items-center gap-2 text-red-500 text-xs mt-1">
                            <AlertCircle size={14} />
                            {error}
                        </div>
                    )}
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-green-600 hover:bg-green-500 text-white font-medium py-3 rounded-xl text-sm transition-all disabled:opacity-50 flex items-center justify-center gap-2"
                    >
                        {loading ? <Loader2 className="animate-spin" size={16} /> : 'Войти'}
                    </button>
                    <button
                        type="button"
                        onClick={() => setStep('phone')}
                        className="w-full text-xs opacity-40 hover:opacity-100 py-1"
                    >
                        Изменить номер
                    </button>
                </form>
            )}

            {step === 'success' && (
                <div className="text-center py-2">
                    <div className="text-sm font-medium text-green-500 mb-1">Авторизация успешна!</div>
                    <p className="text-xs opacity-40">Воркер мониторинга подхватит сессию в течение минуты.</p>
                </div>
            )}
        </div>
    );
};
