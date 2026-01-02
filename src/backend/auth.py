"""
Модуль для валидации Telegram Mini App initData
"""
from fastapi import HTTPException, Header, Depends
from typing import Optional, Dict
import hmac
import hashlib
import urllib.parse
from datetime import datetime, timedelta
import logging
from src.common.config import config

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(levelname)s:%(name)s:%(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.propagate = False # Предотвращаем дублирование, если основной логгер тоже настроен


def validate_init_data(init_data: str, bot_token: str) -> Dict:
    """
    Валидирует Telegram Mini App initData
    
    Args:
        init_data: Строка initData от Telegram
        bot_token: Токен бота для проверки подписи
        
    Returns:
        Dict с распарсенными данными пользователя
        
    Raises:
        HTTPException: Если валидация не прошла
    """
    try:
        # LOG FULL RAW DATA FOR DEBUGGING
        import time
        now = time.strftime("%H:%M:%S")
        try:
            with open('/tmp/init_data_full.log', 'a') as f:
                f.write(f"--- [{now}] FULL RAW ---\n")
                f.write(f"{init_data}\n")
        except:
            pass

        # Парсим параметры из query string
        params = dict(urllib.parse.parse_qsl(init_data))
        
        # Извлекаем hash для проверки
        received_hash = params.pop('hash', '')
        if not received_hash:
            raise ValueError("Missing hash in init data")
            
        # Исключаем signature, если она есть (некоторые SDK ее добавляют)
        params.pop('signature', None)
        
        # Создаем строку для проверки (сортировка по ключу)
        data_check_string = '\n'.join(
            f"{k}={v}" for k, v in sorted(params.items())
        )
        
        # Вычисляем секретный ключ
        # Telegram использует HMAC-SHA256 с ключом "WebAppData" + bot_token
        # Очищаем токен на всякий случай
        bot_token = bot_token.strip()
        
        secret_key = hmac.new(
            "WebAppData".encode(),
            bot_token.encode(),
            hashlib.sha256
        ).digest()
        
        # Вычисляем hash
        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # DEBUG LOGGING (Удалите в продакшене или скройте часть данных)
        import time
        now = time.strftime("%H:%M:%S")
        try:
            with open('/tmp/auth_debug.log', 'a') as f:
                f.write(f"--- [{now}] NEW REQUEST ---\n")
                f.write(f"Raw init_data (first 50): {init_data[:50]}...\n")
                f.write(f"Data check string:\n{data_check_string}\n")
                f.write(f"Calculated hash: {calculated_hash}\n")
                f.write(f"Received hash: {received_hash}\n")
                if calculated_hash != received_hash:
                    f.write(f"SIGNATURE MISMATCH!\n")
        except Exception as e:
            # Если даже файл не пишется, это системная проблема
            print(f"CRITICAL: Failed to write to /tmp/auth_debug.log: {e}", flush=True)
        
        # Проверяем hash
        if calculated_hash != received_hash:
            raise ValueError("Invalid hash - data may be tampered")
        
        # Проверяем время создания (не старше 24 часов)
        auth_date = params.get('auth_date')
        if auth_date:
            try:
                auth_timestamp = int(auth_date)
                auth_datetime = datetime.fromtimestamp(auth_timestamp)
                age = datetime.now() - auth_datetime
                
                if age > timedelta(hours=24):
                    logger.warning(f"Init data expired: {age}")
                    raise ValueError("Init data expired (older than 24 hours)")
            except (ValueError, TypeError) as e:
                logger.warning(f"Invalid auth_date: {e}")
                raise ValueError(f"Invalid auth_date: {e}")
        
        # Парсим user данные если есть
        user_str = params.get('user', '')
        if user_str:
            import json
            try:
                params['user'] = json.loads(user_str)
            except json.JSONDecodeError:
                logger.warning("Failed to parse user data")
        
        logger.info(f"Init data validated successfully for user: {params.get('user', {}).get('id', 'unknown')}")
        return params
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid init data: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error during validation: {e}")
        raise HTTPException(status_code=500, detail="Internal validation error")


async def verify_telegram_auth(
    authorization: Optional[str] = Header(None)
) -> Dict:
    """
    FastAPI dependency для проверки авторизации через Telegram initData
    
    Использование:
        @app.get("/api/endpoint")
        async def endpoint(user_data: dict = Depends(verify_telegram_auth)):
            user_id = user_data.get('user', {}).get('id')
            ...
    """
    if not authorization:
        raise HTTPException(
            status_code=401, 
            detail="Missing Authorization header"
        )
    
    # Ожидаем формат: "tma <init_data>"
    if not authorization.startswith("tma "):
        raise HTTPException(
            status_code=401, 
            detail="Invalid authorization format. Expected: 'tma <init_data>'"
        )
    
    init_data = authorization[4:]  # Убираем префикс "tma "
    
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN not configured")
        raise HTTPException(
            status_code=500,
            detail="Server configuration error"
        )
    
    return validate_init_data(init_data, config.BOT_TOKEN)


def get_user_id(user_data: Dict) -> Optional[int]:
    """
    Извлекает user_id из валидированных данных
    
    Args:
        user_data: Результат verify_telegram_auth
        
    Returns:
        user_id или None
    """
    user = user_data.get('user', {})
    if isinstance(user, dict):
        return user.get('id')
    return None
