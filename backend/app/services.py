from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import safety_engine as eng
from .config import settings
from .models import DoseLog, Medicine, Reminder, User
from .timeutil import display_time, now_local, to_minutes

DISCLAIMER = ("MediGuard AI provides medication information and safety assistance for awareness. "
              "It does not replace professional medical advice, diagnosis or treatment.")


def to_item(m: Medicine) -> eng.MedItem:
    return eng.MedItem(name=m.name, id=m.id, ingredient=m.ingredient, dose=m.dose, time=m.time,
                       food=m.food_instruction)


def active_medicines(db: Session, user: User) -> list[Medicine]:
    return list(db.scalars(select(Medicine).where(Medicine.user_id == user.id, Medicine.status == "Active")
                           .order_by(Medicine.created_at, Medicine.id)))


def safety_for_user(db: Session, user: User):
    meds = active_medicines(db, user)
    report = eng.evaluate([to_item(m) for m in meds])
    return meds, report, eng.summarize(report)


def medicine_out(m: Medicine) -> dict:
    ings, recognized = eng.resolve_ingredients(m.name, m.ingredient)
    return {"id": m.id, "name": m.name, "ingredient": m.ingredient, "resolved_ingredients": ings,
            "recognized": recognized, "dose": m.dose, "time": m.time, "time_display": display_time(m.time),
            "food_instruction": m.food_instruction, "status": m.status, "notes": m.notes,
            "created_at": m.created_at}


def reminder_status(taken: bool, rdate: date, rtime: str, now: datetime) -> str:
    if taken:
        return "Taken"
    if rdate < now.date():
        return "Missed"
    if rdate > now.date():
        return "Upcoming"
    now_min = now.hour * 60 + now.minute
    return "Overdue" if now_min > to_minutes(rtime) + settings.REMINDER_GRACE_MINUTES else "Upcoming"


def reminders_for_date(db: Session, user: User, day: date, report: dict | None = None) -> list[dict]:
    rows = db.execute(
        select(Reminder, Medicine).join(Medicine, Reminder.medicine_id == Medicine.id)
        .where(Reminder.user_id == user.id, Medicine.status == "Active")).all()
    taken = {log.reminder_id: log for log in db.scalars(
        select(DoseLog).where(DoseLog.log_date == day, DoseLog.reminder_id.in_([r.id for r, _ in rows] or [0])))}
    review_ids = set()
    if report:
        for w in report["warnings"]:
            if w["type"] in ("timing", "food"):
                review_ids |= {i for i in w["medicine_ids"] if i is not None}
    now = now_local()
    out = []
    for r, m in sorted(rows, key=lambda x: (x[0].time, x[0].id)):
        log = taken.get(r.id)
        out.append({"id": r.id, "medicine_id": m.id, "medicine_name": m.name, "dose": m.dose, "time": r.time,
                    "time_display": display_time(r.time), "date": day.isoformat(),
                    "status": reminder_status(log is not None, day, r.time, now),
                    "taken_at": log.taken_at if log else None, "timing_review": m.id in review_ids})
    return out


def snapshot_items(meds: list[Medicine]) -> list[dict]:
    return [{"name": m.name, "ingredient": m.ingredient, "dose": m.dose, "time": m.time,
             "food": m.food_instruction} for m in meds]
