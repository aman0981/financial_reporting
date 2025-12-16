from motor.motor_asyncio import AsyncIOMotorClient
from typing import AsyncGenerator, Optional
import os
import datetime
import asyncio

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("MONGODB_DB", "FinancialReporting")

client: AsyncIOMotorClient = None
database = None

def connect_to_mongo():
    global client, database
    if client is None:
        client = AsyncIOMotorClient(MONGODB_URL)
        database = client[DATABASE_NAME]
    print("Connected to MongoDB")

def close_mongo_connection():
    global client
    if client:
        client.close()
        print("Closed MongoDB connection")

async def get_database() -> AsyncGenerator:
    """
    FastAPI dependency to get MongoDB database instance.
    """
    yield database
    
    

