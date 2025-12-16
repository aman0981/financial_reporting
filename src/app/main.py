from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.router import router  as api_router
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from .db.mongodb.client import connect_to_mongo, close_mongo_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    connect_to_mongo()
    yield
    # Shutdown
    close_mongo_connection()

app = FastAPI(lifespan=lifespan)
# app.mount("/static", StaticFiles(directory="src/app/static"), name="static")
app.add_middleware(SessionMiddleware, secret_key="letsauthenticate")
app.include_router(api_router)





