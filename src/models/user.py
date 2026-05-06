from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from src.config.database import Base
from enum import Enum

class roleEnum(str, Enum):
    ADMIN = "admin"
    USER = "user"

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email= Column(String, unique = True, nullable = False)
    phone_no= Column(String, nullable = False)
    password = Column(String, nullable = False)
    role = Column(String, default = roleEnum.USER.value)
    is_active = Column(Boolean, default = True)
    is_verified = Column(Boolean, default = False)
    orders = relationship("Order", back_populates= "costumer")

    def __repr__(self):
        return f"<User is {self.username}>"