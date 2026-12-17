from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import DoseLog, Medicine, Reminder, User
from ..schemas import ReminderIn
from ..services import reminders_for_date, safety_for_user
from ..timeutil import now_local

router = APIRouter(prefix="/reminders", tags=["Reminders"])


def _owned(db: Session, user: User, reminder_id: int) -> Reminder:
    r = db.get(Reminder, reminder_id)
    if not r or r.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Reminder not found.")
    return r


@router.get("")
def list_reminders(day: date | None = Query(None, alias="date"), user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    day = day or now_local().date()
    _, report, _ = safety_for_user(db, user)
    items = reminders_for_date(db, user, day, report)
    return {"date": day.isoformat(), "items": items,
            "taken": sum(1 for i in items if i["status"] == "Taken"), "total": len(items),
            "note": "Reminders organize the schedule but do not change prescribed doses or instructions."}


@router.post("", status_code=status.HTTP_201_CREATED)
def add_reminder(body: ReminderIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    med = db.get(Medicine, body.medicine_id)
    if not med or med.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Medicine not found.")
    if med.status != "Active":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cannot add a reminder for a stopped medicine.")
    exists = db.scalar(select(Reminder).where(Reminder.medicine_id == med.id, Reminder.time == body.time))
    if exists:
        raise HTTPException(status.HTTP_409_CONFLICT, "A reminder at this time already exists for this medicine.")
    r = Reminder(user_id=user.id, medicine_id=med.id, time=body.time)
    db.add(r)
    db.commit()
    db.refresh(r)
    return {"id": r.id, "medicine_id": med.id, "medicine_name": med.name, "time": r.time}


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder(reminder_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(_owned(db, user, reminder_id))
    db.commit()


@router.post("/{reminder_id}/taken")
def mark_taken(reminder_id: int, day: date | None = Query(None, alias="date"),
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = _owned(db, user, reminder_id)
    day = day or now_local().date()
    if day > now_local().date():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Cannot mark a future dose as taken.")
    log = db.scalar(select(DoseLog).where(DoseLog.reminder_id == r.id, DoseLog.log_date == day))
    if not log:  # idempotent
        log = DoseLog(reminder_id=r.id, log_date=day)
        db.add(log)
        db.commit()
        db.refresh(log)
    return {"reminder_id": r.id, "date": day.isoformat(), "status": "Taken", "taken_at": log.taken_at}


@router.delete("/{reminder_id}/taken", status_code=status.HTTP_204_NO_CONTENT)
def undo_taken(reminder_id: int, day: date | None = Query(None, alias="date"),
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = _owned(db, user, reminder_id)
    day = day or now_local().date()
    log = db.scalar(select(DoseLog).where(DoseLog.reminder_id == r.id, DoseLog.log_date == day))
    if log:
        db.delete(log)
        db.commit()
