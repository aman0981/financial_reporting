# tests/conftest.py
from pathlib import Path
import sys

# Add src to Python path explicitly
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import asyncio
import os
import pytest
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.postgresql.database import get_database as get_pg_db
from app.db.mongodb.client import get_database as get_mongo_db, connect_to_mongo, close_mongo_connection

# ---------- EVENT LOOP (for async tests) ----------

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

# ---------- TEST POSTGRES (optional but recommended) ----------

@pytest.fixture(scope="session")
async def test_pg_engine():
    # Use a separate test DB (e.g. local SQLite or separate Postgres DB)
    test_db_url = os.getenv("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    engine = create_async_engine(test_db_url, future=True, echo=False)
    yield engine
    await engine.dispose()

@pytest.fixture(scope="function")
async def test_pg_session(test_pg_engine):
    async_session = sessionmaker(
        bind=test_pg_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with async_session() as session:
        yield session

# Override get_db dependency to use test_pg_session
@pytest.fixture(autouse=True)
def override_pg_dep(test_pg_session):
    async def _override_get_db():
        yield test_pg_session

    app.dependency_overrides[get_pg_db] = _override_get_db
    yield
    app.dependency_overrides.pop(get_pg_db, None)

# ---------- TEST MONGO ----------

@pytest.fixture(scope="session")
def test_mongo_client():
    # Use separate test DB name to avoid polluting real data
    url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    client = AsyncIOMotorClient(url)
    # Ensure Motor uses pytest event loop
    client.get_io_loop = asyncio.get_event_loop
    yield client
    client.close()

@pytest.fixture(scope="function")
async def test_mongo_db(test_mongo_client):
    db = test_mongo_client["FinancialReporting_test"]
    # Cleanup before each test
    await db.drop_collection("responses")
    yield db
    # Optionally drop DB/collections after

# Override Mongo get_database dependency
@pytest.fixture(autouse=True)
def override_mongo_dep(test_mongo_db):
    async def _override_get_database():
        yield test_mongo_db

    app.dependency_overrides[get_mongo_db] = _override_get_database
    yield
    app.dependency_overrides.pop(get_mongo_db, None)

# ---------- FASTAPI TEST CLIENT ----------

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
