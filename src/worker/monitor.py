import asyncio
import logging
from datetime import datetime
from telethon import TelegramClient, events, Button
from telethon.sessions import StringSession
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.types import UserStatusOnline, UserStatusOffline
from src.common.config import config
from src.common.database import db

logger = logging.getLogger(__name__)

class MonitoringWorker:
    def __init__(self):
        self.client = None
        self.bot = None
        self.target_id = None
        self.last_status = None
        self.last_message_id = None

    async def start(self):
        logger.info("🚀 Starting Monitoring Worker...")
        
        # 1. Try to get session from DB first (for owner)
        db_session = db.get_session(config.CHAT_ID)
        if db_session:
            logger.info("📦 Using session from Database")
            session = StringSession(db_session)
        else:
            logger.info("🔑 Using session from .env")
            session = StringSession(config.SESSION_STRING) if config.SESSION_STRING else config.SESSION_FILE
        
        try:
            self.client = TelegramClient(session, config.API_ID, config.API_HASH)
            await self.client.connect()
            
            if not await self.client.is_user_authorized():
                logger.warning("⚠️ Client is not authorized. Please log in via Mini App.")
                return

            # Init Bot Client
            self.bot = TelegramClient('bot_session', config.API_ID, config.API_HASH)
            await self.bot.start(bot_token=config.BOT_TOKEN)
        except Exception as e:
            logger.error(f"🔌 Connection error: {e}")
            return

        # Resolve Target
        try:
            target_entity = await self.client.get_entity(config.TARGET_USER_ID)
            self.target_id = target_entity.id
            logger.info(f"📍 Target resolved: {config.TARGET_USER_ID} -> {self.target_id}")
        except Exception as e:
            logger.error(f"❌ Target resolution failed: {e}")
            return

        # Handlers
        self._register_handlers()
        
        # Periodic check task (Optional, if UserUpdate doesn't catch everything)
        asyncio.create_task(self._periodic_check())

        logger.info("✅ Worker is running")
        await asyncio.gather(
            self.client.run_until_disconnected(),
            self.bot.run_until_disconnected()
        )

    def _register_handlers(self):
        # Listen for status changes
        @self.client.on(events.UserUpdate(self.target_id))
        async def handler(event):
            await self._check_status()

        # GPS Monitoring
        @self.client.on(events.NewMessage(func=lambda e: e.geo))
        async def geo_handler(event):
            if event.sender_id == self.target_id:
                await self._handle_location(event)

    async def _periodic_check(self):
        while True:
            await self._check_status()
            await asyncio.sleep(config.CHECK_INTERVAL)

    async def _check_status(self):
        if not self.target_id: return
        try:
            entity = await self.client.get_entity(self.target_id)
            status = getattr(entity, 'status', None)
            
            is_online = isinstance(status, UserStatusOnline)
            status_type = type(status).__name__
            
            # Save to DB
            db.save_status(status_type, is_online)

            # Notify if changed
            if self.last_status is None or type(self.last_status) != type(status):
                await self._notify_bot(is_online, name=getattr(entity, 'first_name', 'User'))
                self.last_status = status
                
        except Exception as e:
            logger.error(f"Status check error: {e}")

    async def _notify_bot(self, is_online, name):
        text = "🟢 **Онлайн**" if is_online else "🔴 **Оффлайн**"
        msg = f"{text}\n👤 {name}\n🕒 {datetime.now().strftime('%H:%M:%S')}"
        
        try:
            await self.bot.send_message(config.CHAT_ID, msg)
        except Exception as e:
            logger.error(f"Bot notify error: {e}")

    async def _handle_location(self, event):
        # Reuse logic from main.py but points to new DB methods if needed
        loc = event.geo
        lat, lon = loc.lat, loc.long
        db.save_location(event.sender_id, event.chat_id, lat, lon)
        logger.info(f"📍 Location saved for {event.sender_id}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    worker = MonitoringWorker()
    asyncio.run(worker.start())
