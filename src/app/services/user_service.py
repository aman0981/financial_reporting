from ..db.postgresql.repositories import user_repo
from sqlalchemy.ext.asyncio import AsyncSession
from ..core.security import verify_password

class UserService:
    
    async def authenticate_user(self, db: AsyncSession, email: str, password: str) :
        user = await user_repo.get_user_by_email(db, email)
        #if user and user.verify_password(password):
        if user and verify_password(password, user.hashed_password):
            return user
        return None
    
    async def create_user(self, db, email, password, full_name):
        user = await user_repo.create_user(db, email, password, full_name)
        return user
    
    