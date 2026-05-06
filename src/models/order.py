from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from src.config.database import Base
from enum import Enum


class DeliveryStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DELIVERED= "delivered"


class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    size= Column(String, nullable=False)
    quantity= Column(Integer, nullable=False, default=1)
    price= Column(Float, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    order_status= Column(String, default= DeliveryStatus.PENDING)
    
    costumer= relationship("User", back_populates="orders")

