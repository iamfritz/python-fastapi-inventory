
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import users, products, category, dashboard


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.APP_DEBUG
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    users.router,
    prefix=settings.API_PREFIX
)


app.include_router(
    products.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    category.router,
    prefix=settings.API_PREFIX
)

app.include_router(
    dashboard.router,
    prefix=settings.API_PREFIX
)

@app.get("/", tags=["Application"])
def home():
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/health", tags=["Application"])
def health_check():
    return {
        "status": "ok"
    }
