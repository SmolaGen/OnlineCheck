from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import logging
import os
from src.common.config import config
from src.common.database import db
from src.backend.auth import verify_telegram_auth, get_user_id
from src.backend.telegram_auth_logic import auth_manager

# Setup logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))
logger = logging.getLogger(__name__)

app = FastAPI(title="OnlineCheck TMA API")

# CORS configuration - production ready
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
ALLOWED_ORIGINS = (
    ["*"] if DEBUG
    else [
        "https://tg-scan.ru",
        "https://www.tg-scan.ru",
    ]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class StatusPoint(BaseModel):
    timestamp: str
    is_online: bool

class LocationPoint(BaseModel):
    latitude: float
    longitude: float
    timestamp: str
    is_live: bool

class Watchpoint(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    last_status: str

class AuthSendCodeRequest(BaseModel):
    phone: str

class AuthVerifyCodeRequest(BaseModel):
    phone: str
    code: str
    phone_code_hash: str

@app.get("/")
async def root():
    return {"status": "ok", "message": "OnlineCheck API is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint (no auth required)"""
    return {"status": "healthy"}

@app.get("/api/history", response_model=List[StatusPoint])
async def get_history(
    hours: int = 24,
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Get status history - requires Telegram auth"""
    user_id = get_user_id(user_data)
    logger.info(f"User {user_id} requested history for {hours} hours")
    df = db.get_dataframe(hours)
    return df.to_dict('records')

@app.get("/api/locations", response_model=List[LocationPoint])
async def get_locations(
    user_id: int,
    hours: int = 24,
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Get location history - requires Telegram auth"""
    auth_user_id = get_user_id(user_data)
    logger.info(f"User {auth_user_id} requested locations for user {user_id}")
    points = db.get_location_history(user_id, hours)
    return [
        {"latitude": p[0], "longitude": p[1], "timestamp": p[2], "is_live": bool(p[3])} 
        for p in points
    ]

@app.get("/api/watchpoints", response_model=List[Watchpoint])
async def get_watchpoints(
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Get watchpoints - requires Telegram auth"""
    user_id = get_user_id(user_data)
    logger.info(f"User {user_id} requested watchpoints")
    wps = db.get_watchpoints()
    return [
        {"id": p[0], "name": p[1], "latitude": p[2], "longitude": p[3], "last_status": p[4]}
        for p in wps
    ]

@app.get("/api/config")
async def get_app_config(
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Get app config - requires Telegram auth"""
    return {
        "target_user_id": config.TARGET_USER_ID,
        "check_interval": config.CHECK_INTERVAL
    }

# Telegram Authentication Endpoints
@app.get("/api/auth/status")
async def get_auth_status(
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Check if user has a valid Telegram session"""
    user_id = str(get_user_id(user_data))
    is_connected = auth_manager.get_client_status(user_id)
    return {"connected": is_connected}

@app.post("/api/auth/send-code")
async def auth_send_code(
    req: AuthSendCodeRequest,
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Step 1: Request auth code from Telegram"""
    user_id = str(get_user_id(user_data))
    try:
        phone_code_hash = await auth_manager.send_code(user_id, req.phone)
        return {"phone_code_hash": phone_code_hash}
    except Exception as e:
        logger.error(f"Error sending code: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/auth/verify-code")
async def auth_verify_code(
    req: AuthVerifyCodeRequest,
    user_data: Dict = Depends(verify_telegram_auth)
):
    """Step 2: Verify code and save session"""
    user_id = str(get_user_id(user_data))
    try:
        success = await auth_manager.verify_code(user_id, req.phone, req.phone_code_hash, req.code)
        return {"success": success}
    except Exception as e:
        logger.error(f"Error verifying code: {e}")
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
