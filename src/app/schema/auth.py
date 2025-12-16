from pydantic import BaseModel, EmailStr, Field

# Schema for creating a user
class Register(BaseModel):
    email: EmailStr = Field(...) #... means mandatory/required
    password: str = Field(..., max_length=10)
    full_name: str = Field(...)

# Schema for updating a user (e.g., changing email or activity status)
class Login(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(..., max_length=10)

