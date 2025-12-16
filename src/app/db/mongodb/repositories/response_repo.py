from datetime import datetime, timezone
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

async def save_upload_response(
    db: AsyncIOMotorDatabase,
    user_email: str,
    input_type: str,
    response_data: dict,
    raw_input: Optional[str] = None
):
    """
    Save upload response to MongoDB responses collection.
    """
    collection = db["responses"]
    
    doc = {
        "user_email": user_email,
        "input_type": input_type,  # "csv" or "html"
        "timestamp": datetime.now(timezone.utc),
        "response": response_data,
        "raw_input": raw_input[:10000] if raw_input and len(raw_input) > 10000 else raw_input  # Truncate large inputs
    }
    await collection.insert_one(doc)
    print(f"Response saved of {user_email} in mongodb")