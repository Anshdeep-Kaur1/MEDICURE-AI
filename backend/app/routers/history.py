from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import safety_engine as eng
from ..database import get_db
from ..deps import get_current_user
from ..models import PrescriptionSnapshot, User
from ..schemas import SnapshotIn
from ..services import DISCLAIMER, active_medicines, safety_for_user, snapshot_items
from ..timeutil import now_local

router = APIRouter(prefix="/history", tags=["History"])


def _snap_out(s: PrescriptionSnapshot) -> dict:
    return {"id": s.id, "label": s.label, "created_at": s.created_at, "medicine_count": len(s.items)}


def _owned(db: Session, user: User, sid: int) -> PrescriptionSnapshot:
    s = db.get(PrescriptionSnapshot, sid)
    if not s or s.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Snapshot not found.")
    return s


@router.get("/snapshots")
def list_snapshots(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(PrescriptionSnapshot).where(PrescriptionSnapshot.user_id == user.id)
                      .order_by(PrescriptionSnapshot.created_at.desc(), PrescriptionSnapshot.id.desc()))
    return [_snap_out(s) for s in rows]


@router.post("/snapshots", status_code=status.HTTP_201_CREATED)
def create_snapshot(body: SnapshotIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Saves the current active medicine list as a dated prescription snapshot."""
    meds = active_medicines(db, user)
    if not meds:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Add at least one medicine before saving a snapshot.")
    label = body.label or now_local().strftime("%d %b %Y")
    s = PrescriptionSnapshot(user_id=user.id, label=label, items=snapshot_items(meds))
    db.add(s)
    db.commit()
    db.refresh(s)
    return _snap_out(s)


@router.delete("/snapshots/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_snapshot(snapshot_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(_owned(db, user, snapshot_id))
    db.commit()


@router.get("/compare")
def compare(previous_id: int | None = Query(None), current_id: int | None = Query(None),
            user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Compare two snapshots. Defaults: the two newest snapshots; with only one snapshot it is
    compared against the live active medicines."""
    snaps = list(db.scalars(select(PrescriptionSnapshot).where(PrescriptionSnapshot.user_id == user.id)
                            .order_by(PrescriptionSnapshot.created_at.desc(), PrescriptionSnapshot.id.desc())))
    if previous_id is not None:
        prev = _owned(db, user, previous_id)
    elif current_id is not None:
        prev = next((s for s in snaps if s.id != current_id), None)
        if prev is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No other snapshot available to compare with.")
    elif len(snaps) >= 2:
        prev = snaps[1]
    elif snaps:
        prev = snaps[0]
    else:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Save a prescription snapshot first to enable comparison.")

    if current_id is not None:
        cur = _owned(db, user, current_id)
    elif previous_id is None and len(snaps) >= 2:
        cur = snaps[0]
    else:
        cur = None
    if cur is not None:
        cur_side = {"id": cur.id, "label": cur.label, "date": cur.created_at, "count": len(cur.items)}
        cur_items = cur.items
    else:
        live = active_medicines(db, user)
        cur_items = snapshot_items(live)
        cur_side = {"id": None, "label": "Current profile", "date": now_local(), "count": len(live)}

    result = eng.compare_items(prev.items, cur_items)
    return {"previous": {"id": prev.id, "label": prev.label, "date": prev.created_at, "count": len(prev.items)},
            "current": cur_side, **result}


@router.get("/report")
def safety_report(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Printable-style JSON safety report for the current medicine profile."""
    meds, report, summary = safety_for_user(db, user)
    return {"generated_at": now_local(), "patient": {"name": user.name},
            "medicines": [{"name": m.name, "dose": m.dose, "time": m.time, "ingredient": m.ingredient} for m in meds],
            "summary": summary, "warnings": report["warnings"], "unverified_medicines": report["unverified"],
            "disclaimer": DISCLAIMER}
