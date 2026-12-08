
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.dependencies import get_current_user

from app.routers import (
    auth,
    users,
    products,
    category,
    dashboard
)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.APP_DEBUG
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Public authentication endpoints.
app.include_router(
    auth.router,
    prefix=settings.API_PREFIX
)


# Authentication required for these routers.
protected = [
    Depends(get_current_user)
]


app.include_router(
    users.router,
    prefix=settings.API_PREFIX,
    dependencies=protected
)

app.include_router(
    products.router,
    prefix=settings.API_PREFIX,
    dependencies=protected
)

app.include_router(
    category.router,
    prefix=settings.API_PREFIX,
    dependencies=protected
)

app.include_router(
    dashboard.router,
    prefix=settings.API_PREFIX,
    dependencies=protected
)


@app.get("/", tags=["Application"])
def home():

    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/health", tags=["Application"])
def health_check():

    return {"status": "ok"}
