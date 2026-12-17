from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..services import DISCLAIMER, medicine_out, reminders_for_date, safety_for_user
from ..timeutil import now_local

router = APIRouter(tags=["Dashboard"])


@router.get("/dashboard")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meds, report, summary = safety_for_user(db, user)
    today = now_local().date()
    reminders = reminders_for_date(db, user, today, report)
    attention = summary["high"] + summary["caution"]
    return {
        "user": {"name": user.name, "first_name": user.first_name, "initials": user.initials},
        "stats": {
            "current_medicines": {"value": len(meds), "subtitle": "Active medications"},
            "safety_warnings": {"value": summary["total"], "needs_attention": attention,
                                "subtitle": "Needs attention" if attention else "Nothing urgent"},
            "todays_reminders": {"value": len(reminders),
                                 "taken": sum(1 for r in reminders if r["status"] == "Taken"),
                                 "subtitle": "Medication schedules"},
            "interaction_status": {"value": summary["status"], "pairs_checked": report["pairs_checked"],
                                   "subtitle": f"{report['pairs_checked']} pair checks completed"},
        },
        "medicines": [medicine_out(m) for m in meds[:5]],
        "safety": summary,
        "reminders": [{**r, "display_status": "Done" if r["status"] == "Taken" else r["status"]}
                      for r in reminders],
        "unverified_medicines": report["unverified"],
        "disclaimer": DISCLAIMER,
    }
