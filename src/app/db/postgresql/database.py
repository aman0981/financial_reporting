from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from ...config import settings

DATABASE_URL= settings.DATABASE_URL
  # Or your preferred database

engine = create_async_engine(DATABASE_URL)
print("SQL DB Connected ")
SessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_database():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
      print(f"No SQL db instance: {e}")
    finally:
        await db.close()