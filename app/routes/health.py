from fastapi import APIRouter,Depends


from sqlalchemy import text
from sqlalchemy.orm import Session
from app.dependencies.db import get_db
router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "Helpdesk FastAPI is running"
    }



@router.get("/db-health")
def db_health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "message": "Database connection is working"
    }
