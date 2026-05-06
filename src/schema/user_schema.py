from pydantic import BaseModel, EmailStr, Field

class SignUpRequest(BaseModel):
    username:str = Field()
    email: EmailStr = Field()
    phone_no: str = Field(...,min_length=10, max_length=15)
    password: str = Field(...,min_length=6)
    role: str = Field(default="user")