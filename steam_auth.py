from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import httpx
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt

from . import schemas
from .config import settings


ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours for a game session
STEAM_PUBLIC_USER_VERIFICATION_URL = "https://partner.steam-api.com/ISteamUserAuth/AuthenticateUserTicket/v1/"


router = APIRouter(
    prefix="/steam_auth",
    tags=["SteamAuth"]
)
security = HTTPBearer()


async def get_current_steam_user(auth: HTTPAuthorizationCredentials = Depends(security)):
    token = auth.credentials

    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        steam_id: str = payload.get("sub")

        print(payload)
        print(steam_id)

        if steam_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return steam_id

    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")


def get_http_client(request: Request) -> httpx.AsyncClient:
    '''
    Dependency function - Use request.app.state
    '''
    return request.app.state.http_client


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.jwt_algorithm)


@router.post("/")
async def auth_steam_user(
    payload: schemas.UserAuth, 
    client: httpx.AsyncClient = Depends(get_http_client)
):
    
    # Legacy steam verification need to hex the ticket
    # import base64 
    # ticket_hex = base64.b64decode(payload.ticket).hex()

    params = {
        "key": settings.steam_publisher_key,
        "appid": settings.steam_app_id,
        "ticket": payload.ticket,
        "identity": settings.steam_identity,
    }

    response = await client.get(STEAM_PUBLIC_USER_VERIFICATION_URL, params=params)
    response.raise_for_status()

    data = response.json()

    if "error" in data.get("response", {}):
        error = data["response"]["error"]
        raise ValueError(f"Steam auth error {error['errorcode']}: {error['errordesc']}")

    steam_params = data["response"]["params"]

    if steam_params["result"] != "OK":
        raise ValueError(f"Steam ticket invalid: {steam_params['result']}")
    
    if steam_params["vacbanned"] or steam_params["publisherbanned"]:
        raise ValueError("User is banned")
    
    access_token = create_access_token(data={"sub": payload.steam_id})

    return {"access_token": access_token, "token_type": "bearer"}
