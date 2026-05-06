from src.models.order import Order, DeliveryStatus
from src.schema.order_schema import OrderRequest, OrderResponse
from src.utils.role import get_current_user
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Depends
from src.utils.menu import menu
from sqlalchemy import select

def calculate_price(size:str, pizza_type:str, quantity: int, toppings:bool)-> float:
    """calculate the total amount for an order based in the size, pizza type"""
    if size not in menu:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
                DETAIL="Invalid pizza size"
        )
    if pizza_type not in menu[size]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid pizza type specified"
        )
    base_price=menu[size][pizza_type]
    toppings_price= menu[size][pizza_type.toppings] if toppings else 0
    total_price = (base_price + toppings_price)* quantity
    return total_price

class OrderService:

    @staticmethod
    def create_order(db:Session, order_request:OrderRequest, current_user=Depends(get_current_user)) -> OrderRequest:
        """creates a new order for the current user"""
        new_order=Order(
            size= order_request.size,
            quantity=order_request.quantity,
            price=calculate_price(order_request.size, order_request.pizza_type, order_request.quantity, order_request.toppings),
            pizza_type=order_request.pizza_type,
            toppings=order_request.toppings,
            address=order_request.address,
            user_id=current_user.id
            )
        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        return OrderResponse.form_orm(new_order)


        @staticmethod
        def get_order_by_id(db:Session, order_id:int, current_user = Depends(get_current_user))-> OrderResponse:
            """retrives an order by id by the current user"""
            order = db.scalars(select(Order).where(Order.id == order_id, Order.user_id == current_user.id)).first()
            if not order:
                raise HTTPException(
                    status_code = status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            return order


        
        @staticmethod
        def update_order_status(db:session, order_id:int, new_status:UpdateOrderStatusRqust, current_user=Depends(get_current_user)) -> OrderResponse:
            """Updates the status of an order by id"""
            order_to_update = db.query.filter_by(Order.id==order_id).first()
            if not order_to_update:
                raise HTTPException(
                    status_code = status.HTTP_404_NOT_FOUND,
                    detail="order not found"
                )
            order_to_update.order_status = new_status.order_status
            db.commit()
            db.refresh(order_to_update)
            return order_to_update
            
        @staticmethod
        def get_order_status(db:Session, order_id:int, current_user=Depends(get_current_user))-> str:
            """retrieves the status of an order by id"""
            order = db.scalars(select(Order).where(Order.id == order_id)).first()


            if not order:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Order not found"
                )
            if order.user_id != current_user.id and current_user.role != "admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not authorized to view this order status"
                )
            return order.order_status