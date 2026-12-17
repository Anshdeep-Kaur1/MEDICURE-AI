from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import safety_engine as eng
from ..database import get_db
from ..deps import get_current_user
from ..models import Medicine, Reminder, User
from ..schemas import MedicineIn, MedicineUpdate, SimulateIn
from ..services import active_medicines, medicine_out, to_item
from ..timeutil import utcnow

router = APIRouter(prefix="/medicines", tags=["Medicines"])


def _get_owned(db: Session, user: User, medicine_id: int) -> Medicine:
    m = db.get(Medicine, medicine_id)
    if not m or m.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Medicine not found.")
    return m


@router.get("")
def list_medicines(status_filter: str = Query("all", alias="status", pattern="^(all|Active|Stopped)$"),
                   user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = select(Medicine).where(Medicine.user_id == user.id).order_by(Medicine.created_at, Medicine.id)
    if status_filter != "all":
        q = q.where(Medicine.status == status_filter)
    return [medicine_out(m) for m in db.scalars(q)]


@router.get("/catalog")
def catalog(q: str = Query("", max_length=50), limit: int = Query(20, ge=1, le=100),
            user: User = Depends(get_current_user)):
    """Known medicine/brand names for autocomplete and the what-if dropdown."""
    names = eng.known_names()
    q = q.strip().lower()
    if q:
        names = [n for n in names if q in n]
    return {"items": [n.title() for n in names[:limit]], "total_known": len(names)}


@router.post("", status_code=status.HTTP_201_CREATED)
def add_medicine(body: MedicineIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dup = db.scalar(select(Medicine).where(Medicine.user_id == user.id, Medicine.status == "Active",
                                           func.lower(Medicine.name) == body.name.lower()))
    if dup:
        raise HTTPException(status.HTTP_409_CONFLICT, f"{body.name} is already in your active medicines.")
    m = Medicine(user_id=user.id, name=body.name, ingredient=body.ingredient, dose=body.dose, time=body.time,
                 food_instruction=body.food_instruction, notes=body.notes)
    db.add(m)
    db.flush()
    if body.time and body.create_reminder:
        db.add(Reminder(user_id=user.id, medicine_id=m.id, time=body.time, auto=True))
    db.commit()
    db.refresh(m)
    meds = active_medicines(db, user)
    report = eng.evaluate([to_item(x) for x in meds])
    new = [w for w in report["warnings"] if m.id in w["medicine_ids"]]
    return {"medicine": medicine_out(m), "new_warnings": new}


@router.post("/simulate")
def simulate(body: SimulateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """What-if simulation: nothing is saved."""
    current = [to_item(m) for m in active_medicines(db, user)]
    cand = eng.MedItem(name=body.name.strip(), ingredient=body.ingredient, dose=body.dose, time=body.time,
                       food=body.food_instruction)
    return eng.simulate(current, cand)


@router.get("/{medicine_id}")
def get_medicine(medicine_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return medicine_out(_get_owned(db, user, medicine_id))


@router.patch("/{medicine_id}")
def update_medicine(medicine_id: int, body: MedicineUpdate, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    m = _get_owned(db, user, medicine_id)
    data = body.model_dump(exclude_unset=True)
    for field in ("name", "ingredient", "dose", "food_instruction", "notes"):
        if field in data and (data[field] is not None or field in ("ingredient", "dose", "notes")):
            setattr(m, field, data[field].strip() if isinstance(data[field], str) else data[field])
    if "time" in data:
        m.time = data["time"]
        for r in list(m.reminders):
            if r.auto and data["time"]:
                r.time = data["time"]
            elif r.auto:
                db.delete(r)  # time cleared -> drop the auto reminder
        if data["time"] and not any(r.auto for r in m.reminders):
            db.add(Reminder(user_id=user.id, medicine_id=m.id, time=data["time"], auto=True))
    if data.get("status"):
        m.status = data["status"]
        m.stopped_at = utcnow() if data["status"] == "Stopped" else None
    db.commit()
    db.refresh(m)
    return medicine_out(m)


@router.delete("/{medicine_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_medicine(medicine_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(_get_owned(db, user, medicine_id))
    db.commit()
