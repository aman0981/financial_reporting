from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.user import User
from typing import Optional
from ....core.security import get_password_hash

async def create_user(db: AsyncSession, email: str, password: str, full_name: Optional[str] = None) -> User:
        
        #user.set_password(password)
        hashed_password=get_password_hash(password)
        user = User(email=email, full_name=full_name, hashed_password=hashed_password)
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user
    
async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).filter(User.email == email))
    return result.scalars().first()
