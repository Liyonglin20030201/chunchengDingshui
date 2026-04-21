from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, products, cart, orders, addresses, stores, announcements
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="春城订水API",
    description="昆明春城居民订水平台API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(products.router, prefix="/api/products", tags=["商品"])
app.include_router(cart.router, prefix="/api/cart", tags=["购物车"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单"])
app.include_router(addresses.router, prefix="/api/addresses", tags=["地址"])
app.include_router(stores.router, prefix="/api/stores", tags=["门店"])
app.include_router(announcements.router, prefix="/api/announcements", tags=["公告"])

@app.get("/")
def root():
    return {"message": "欢迎使用春城订水API"}
