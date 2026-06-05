from fastapi import FastAPI
from app.core.config import settings
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.tickets import router as tickets_router
from app.routes.comments import router as comments_router

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
    )

    app.include_router(health_router, prefix=settings.API_V1_PREFIX)
    app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
    app.include_router(tickets_router, prefix=settings.API_V1_PREFIX)
    app.include_router(comments_router, prefix=settings.API_V1_PREFIX)
    return app


app = create_app()