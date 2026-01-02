import logging
import asyncio
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError
from src.common.config import config
from src.common.database import db
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class AuthManager:
    def __init__(self):
        # Храним активные клиенты на время процесса входа: {user_id: client}
        self.pending_clients: Dict[str, TelegramClient] = {}

    async def send_code(self, user_id: str, phone: str) -> str:
        """Инициирует вход в Telegram и возвращает phone_code_hash"""
        logger.info(f"Sending code to {phone} for user {user_id}")
        
        # Если клиент уже висит (например, повторный запрос), отключаем старый
        if user_id in self.pending_clients:
            try:
                await self.pending_clients[user_id].disconnect()
            except:
                pass

        client = TelegramClient(StringSession(), config.API_ID, config.API_HASH)
        await client.connect()
        
        result = await client.send_code_request(phone)
        self.pending_clients[user_id] = client
        return result.phone_code_hash

    async def verify_code(self, user_id: str, phone: str, phone_code_hash: str, code: str) -> bool:
        """Завершает вход, сохраняет сессию в БД и возвращает True в случае успеха"""
        if user_id not in self.pending_clients:
            raise ValueError("No pending session for this user. Please request code again.")

        client = self.pending_clients[user_id]
        try:
            await client.sign_in(phone, code, phone_code_hash=phone_code_hash)
            
            # Если мы здесь, вход успешен. Сохраняем сессию.
            session_string = client.session.save()
            db.save_session(user_id, session_string)
            
            # Отключаем временный клиент
            await client.disconnect()
            del self.pending_clients[user_id]
            return True
        except SessionPasswordNeededError:
            # Двухфакторка пока не реализована для простоты, но можно добавить
            logger.warning(f"2FA required for user {user_id}")
            raise HTTPException(status_code=401, detail="2FA_REQUIRED")
        except Exception as e:
            logger.error(f"Verify code error: {e}")
            raise e

    def get_client_status(self, user_id: str) -> bool:
        """Проверяет, есть ли сохраненная сессия для пользователя"""
        return db.get_session(user_id) is not None

auth_manager = AuthManager()
