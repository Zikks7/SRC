from src.service.order_service import OrderService
from src.schema.order_schema import OrderRequest, OrderResponse
from src.utils.role import role_required, get_current_user
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.config.database import get_db


order_router = APIRouter(prefix="/order", tags= ["Order"])


@order_router.post(
    path="",
    status_code=201,
    summary="create a new order",
    description = "This endpoint create a new order",
    responses={
        201:{
            "description":"Order created successfully",
            "content":{
                "application/json":{
                    "example":{
                        "id": 1,
                        "size": "medium",
                        "quantity": 2,
                        "price": 25.6,
                        "pizza_type": "margherita",
                        "toppings": "mushrooms, olives",
                        "order_status": "pending",
                        "user_id": "12345",
                        "address": "123 Pizza St, Flavour Town"
                    }
                }
            }
        },
        400:{
            "description": "Bad Request - Invlid order details",
            "content":{
                "application/json":{
                    "example":{
                        "detail":"Invaid pizza size"
                    }
                }
            }
        },
        401:{
            "description":"Unauthorized - Invalid or missing token",
            "content":{
                "application/json":{
                    "example":{
                        "detail":"Authorization token is missing"
                    }
                }
            }
        }
    }
)
def create_order(
    order_request: OrderRequest,
    db: Session = Depends(get_db),
    current_user = role_required (["user"]),
)-> OrderResponse:
    """This endpoint creates a new order for the user"""
    order = OrderService.create_order(db, order_request, current_user)
    return order


@order_router.get(
    path="/order.{order_id}",
    response_model=OrderResponse,
    status_code = 200,
    summary = "Get order by ID",
    description = "This endpoint retrieves an order by its id for the current user",
    responses = {
        200:{
            "description":"Order created successfully",
            "content":{
                "application/json":{
                    "example":{
                        "id": 1,
                        "size": "medium",
                        "quantity": 4,
                        "price": 65,
                        "pizza_type": "pepperoni",
                        "toppings": "extra cheese",
                        "order_status": "in-transit",
                    }
                }
            }
        },
        401:{
            "description": "Unauthorized - Invalid or missing token",
            "content":{
                "application/json":{
                    "example":{
                        "detail":"Authorization token is missing"
                    }
                }
            }
        },
        404:{
            "description":"Not found - Order does not exist",
            "content":{
                "application/json":{
                    "example":{
                        "detail":"Order not found"
                    }
                }
            }
        },
        500:{
            "description": "Internal Server Error",
            "content":{
                "application/json":{
                    "example":{
                        "detail":"An unexpected error occurred"
                    }
                }
            }
        }
    }
)
def get_order_by_id(
    order_id:int,
    db:Session=Depends(get_db),
    current_user=role_required(["user"])
)-> OrderResponse:
    """This endpoint retrieves an ordr by it's id for the current user"""
    order= OrderService.get_order_by_id(db, order_id, current_user)
    return order

@order_router.get(
    path="/orders",
    response_model=list[OrderResponse],
    status_code=200,
    summary="Get all orders",
    description="This endpoint retrieves all orders. Adins can see all orders, user can see their ouwn orders only.",
    responses={
        200:
        {
            "description":"Order retrieved succesfully",
            "content":
            {
                "appliation/json":
                {
                    "example":
                    [
                        {   "id":1,
                            "size":"medium",
                            "quantity":4,
                            "price":65,
                            "pizza_type":"pepperoni",
                            "toppings":"Extra cheese",
                            "order_status":"in-transit"
                        },
                        {
                            "id":3,
                            "size":"medium",
                            "quantity":4,
                            "price":65,
                            "pizza_type":"pepperoni",
                            "toppings":"extra cheese",
                            "order_transit":"in-transit"
                        }
                    ]
                }
            }
        },
    401:{
        "description":"Unauthorized - INvalid or issing token",
        "content":{
            "application/json":{
                "example":{
                    "detail":"Authorization token is missing"
                }
            }
        }
    },
    404:{
        "description":"Not Found - No orders available",
        "content":{
            "application/json":{
                "example":{
                    "detail":"No orders found"
                }
            }
        }
    }
    }
)
def get_all_orders(db:Session=Depends(get_db), current_user=Depends(role_required(["admin","user"])))-> list[OrderResponse]:
    """This endpoint retrieves all orders. Adins can see all orders, users can see their own orders only."""
    orders = OrderService.get_all_orders(db, current_user)
    return orders