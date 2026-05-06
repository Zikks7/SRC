from src.models.user import User
from src.utils.response import failure_response, success_response
from passlib.context import CryptContext
from src.schema.login_schema import loginResponse, loginRequest, otpVerificationRequest, forgottenPasswordRequest, resetPassword
from src.schema.user_schema import SignUpRequest
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from src.config.config import settings
from datetime import datetime, timedelta, timezone
import bcrypt, random
import jwt
from src.utils.temp_db import reddis_client
from src.utils.mail import send_email
from sqlalchemy import select

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password:str)->str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str)-> bool:
    return pwd_context.verify(plain_password, hashed_password)

def otp_generator():
    otp= random.randint(100000, 9999999)
    return otp

class AuthService():
    """Service class for authentification related operations"""

    @staticmethod
    def hash_password(password:str) -> str:
        "Hashes password of a user"
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hash(password.encode("utf-8"),salt)
        return hashed_password.decode("utf-8")

    @staticmethod
    def create_access_token(data:dict, expiration_time:Optional[timedelta]=None) -> str:
        data_to_encode = data.copy()
        if expiration_time:
            expires = datetime.now(timezone.utc) + expiration_time
        else:
            expires = datetime.now(timezone.utc) + timedelta(
                minutes=settings.JWT_ACCESS_TOKEN_EXPIRES
        )

        data_to_encode.update({"exp": expires, "type":"access"})
        encode_jwt = jwt.encode(data_to_encode, settings.JWT_SECRET_KEY, algorithm = settings.JWT_ALGORITHM)
        return encode_jwt

    @staticmethod
    def refresh_token(data: dict, expiration_time: Optional[timedelta] = None) -> str:
        data_to_encode = data.copy()

        if expiration_time:
            expires = datetime.now(timezone.utc) + expiration_time
        else:
            expires = datetime.now(timezone.utc) + timedelta(
                days=settings.JWT_REFRESH_TOKEN_EXPIRES
            )

        data_to_encode.update({"exp": expires, "type": "refresh"})

        encoded_refresh_jwt = jwt.encode(
            data_to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )

        return encoded_refresh_jwt


    @staticmethod
    async def create_user(user_data: SignUpRequest, db:Session):
        """Register a new user in the database"""
        if db.scalars(select(User).where(User.email == user_data.email)).first():
            raise HTTPException(status_code= status.HTTP_409_CONFLICT, detail="Email already exists please choose a different email adress")
        if db.scalars(select(User).where(User.username == user_data.username)).first():
            raise HTTPException(status_code= status.HTTP_409_CONFLICT, detail="Username already exists please choose a different username")
        password_hash = get_password_hash(user_data.password)
        otp = otp_generator()
        temp_info = reddis_client().hset(
            f"user:{user_data.email}",
            mapping=            {    
                "email" : user_data.email,
                "username": user_data.username,
                "password": password_hash,
                "phone_no": user_data.phone_no,
                "role":user_data.role,
                "otp":otp,
            }
        )
        reddis_client().expire(f"user: {user_data.email}", timedelta(minutes = 5))
        await send_email(
            subject = "Email Verification",
            recipients = user_data.email,
            template_name = "otp_sender.html",
            context = {"username" : user_data.username, "otp": otp}
        )

        new_user = {
            "email": user_data.email,
            "username": user_data.username,
            "phone_no": user_data.phone_no,
            "role": user_data.role
        }

        return new_user

    @staticmethod
    def verify_otp(db:Session, data: otpVerificationRequest):
        """"Verify the otp provided by the user"""
        email= data.email
        otp = int(data.otp)
        temp_info = reddis_client().hgetall(f"user:{email}")
        if not temp_info:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "User not found")
        stored_otp = int (temp_info.get("otp"))
        if stored_otp != otp:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "Invalid OTP")
        new_user = User(
            email = temp_info.get("email"),
            username = temp_info.get("username"),
            phone_no = temp_info.get("phone_no"),
            password = temp_info.get("password"),
            role = temp_info.get("role")
        )
        db.add(new_user)
        db.commit()
    
        return new_user

    @staticmethod
    def login(db:Session, Login_detail:loginRequest):
        """Login a user and returns token"""
        user = db.scalars(select(User).where(User.email == Login_detail.email)).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail = "User not found")
        if not verify_password(
            Login_detail.password,
            user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials")
        access_token=AuthService.create_access_token(data={"id":user.id, "sub": user.email, "role": user.role})
        refresh_token=AuthService.refresh_token(data={"id":user.id, "sub":user.email, "role":user.role})
        data= {"email": user.email, "role": user.role, "access_token": access_token, "refresh_token": refresh_token}
        return success_response(
            status_code = 200,
            message = "User logged in successfully",
            data = {"details": data}
        )


    @staticmethod
    async def forgetpassword(db:Session, passwordschema:forgottenPasswordRequest):
        "Use if password has been forgotten"
        try:
            email = passwordschema.email
            user = db.scalars(select(User).where(User.email == email)).first()
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Email not found")

            otp_use = otp_generator()

            temp_info = reddis_client().hset(
                f"user:{email}",
                mapping={
                    "email":email,
                    "otp":otp_use
                }
            )
            reddis_client().expire(f"user:{email}", timedelta(minutes=5))
            await send_email(
                subject = "Password Reset Request",
                recipients = email,
                template_name = "password_reset.html",
                context={"otp": otp_use}
            )
            return {
                "message": "OTP verified successfully"
            }
        except Exception as e:
            return failure_response(
                status_code = 400,
                message = "An issue occured."
            )


    @staticmethod
    def changepassword(db:Session, resetschema:resetPassword):
        "Use to change password"
        email=resetschema.email
        otp = int(resetschema.otp)
        password = resetschema.new_password
        temp_info = reddis_client().hgetall(f"user:{email}")
        if not temp_info:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "Email not found")
        stored_otp = int(temp_info.get("otp"))
        if stored_otp != otp:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail = "Invalid OTP")
        user = db.scalars(select(User).where(User.email == email)).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail = "User not found")
        user.password = get_password_hash(password)
        db.commit()
        return {"message": "Password changed successful"}