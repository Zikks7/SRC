from pydantic import BaseModel, EmailStr, Field
from typing_extensions import Literal

class loginRequest(BaseModel):
    email: EmailStr = Field()
    password: str = Field()


class loginResponse(BaseModel):
    email: EmailStr
    role: Literal["user", "admin"]
    access_token: str 
    refresh_token: str

class otpVerificationRequest(BaseModel):
    email: EmailStr = Field()
    otp: int = Field()

class forgottenPasswordRequest(BaseModel):
    email: EmailStr = Field()

class resetPassword(BaseModel):
    email: EmailStr = Field()
    new_password: str  
    otp: int = Field()