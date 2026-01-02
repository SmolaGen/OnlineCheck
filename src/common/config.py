import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram API
    API_ID = int(os.getenv('TELEGRAM_API_ID', '0'))
    API_HASH = os.getenv('TELEGRAM_API_HASH', '')
    
    # Bot & Session
    BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    SESSION_STRING = os.getenv('TELEGRAM_SESSION_STRING', '')
    SESSION_FILE = os.getenv('TELEGRAM_SESSION_FILE', 'session')
    
    # App Settings
    CHAT_ID = int(os.getenv('TELEGRAM_CHAT_ID', '0'))
    TARGET_USER_ID = os.getenv('TARGET_USER_ID', '')
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL', '30'))
    
    # Database
    DB_PATH = os.getenv('DB_PATH', 'status_history.db')
    
    # Logs
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()

config = Config()
