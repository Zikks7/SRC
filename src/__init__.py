from fastapi import FastAPI, CORSMiddleware
from src.routes.auth_route import auth_router
from src.routes.order_route import order_router
from src.config.database import Base, engine
from src.models.user import User
from src.models.order import Order

app= FastAPI(
    title="Pizza delivery project",
    summary="This Api is for tracking the order status of pizza"
)
Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix = "/auth", tags = {"Authentication"})
app.include_router(order_router, prefix = "/order", tags = {"Orders"})

@app.get('/')
async def home():
    """Landing page"""
    return "Welcome to this api"

app.add_middleware(
    CORSMiddleware,
    allow_origins={"*"},
    allow_credentials=True,
    allow_methods=["*"],
    allow_headings=["*"]
)