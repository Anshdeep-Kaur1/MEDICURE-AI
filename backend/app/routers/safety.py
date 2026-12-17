from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..services import DISCLAIMER, safety_for_user

router = APIRouter(tags=["Warnings"])


@router.get("/warnings")
def warnings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _, report, summary = safety_for_user(db, user)
    return {"summary": summary, "warnings": report["warnings"], "unverified_medicines": report["unverified"],
            "disclaimer": DISCLAIMER}
