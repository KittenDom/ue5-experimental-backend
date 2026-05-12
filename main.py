from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import httpx
from contextlib import asynccontextmanager

from . import routerInventory, steam_auth
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = httpx.AsyncClient()
    app.state.http_client = client # Startup: Create the client and attach to app state
    yield
    await client.aclose() # Shutdown: Clean up


tags_metadata = [
    {
        "name": "Inventory",
        "description": "Operations to track and persist player items.",
        "externalDocs": {
            "description": "Items Wiki (WIP)",
            "url": "https://example-game.com/inventory",
        },
    },
    {
        "name": "SteamAuth",
        "description": "Secure login, ISteamUserAuth, JWT, and session management.",
    },
]


app = FastAPI(
    title="UE5 Backend",
    lifespan=lifespan,
    debug=settings.debug,
    openapi_tags=tags_metadata,
    docs_url='/docs')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['GET', 'POST'],
    allow_headers=['*'],
)

app.include_router(steam_auth.router)
app.include_router(routerInventory.router)


@app.get("/")
async def root():
    return {"message": "Hello from UE5 Backend"}
