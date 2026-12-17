from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import assistant as ai
from ..safety_engine import compare_items
from ..database import get_db
from ..deps import get_current_user
from ..models import ChatMessage, PrescriptionSnapshot, User
from ..schemas import ChatIn
from ..services import active_medicines, safety_for_user, snapshot_items

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])
SUGGESTIONS = ["Why did I get this warning?", "What changed in my prescription?", "Explain my interaction graph",
               "What should I verify?"]
GREETING = ("Hi! I can explain medication safety information in simple language. Ask me about a warning, "
            "medicine relationship or prescription change.")


@router.get("/history")
def history(limit: int = Query(50, ge=1, le=200), user: User = Depends(get_current_user),
            db: Session = Depends(get_db)):
    rows = list(db.scalars(select(ChatMessage).where(ChatMessage.user_id == user.id)
                           .order_by(ChatMessage.id.desc()).limit(limit)))[::-1]
    return {"greeting": GREETING, "suggestions": SUGGESTIONS,
            "messages": [{"id": r.id, "role": r.role, "text": r.text, "sources": r.sources,
                          "created_at": r.created_at} for r in rows]}


@router.post("/chat")
def chat(body: ChatIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meds, report, summary = safety_for_user(db, user)
    changes = None
    snaps = list(db.scalars(select(PrescriptionSnapshot).where(PrescriptionSnapshot.user_id == user.id)
                            .order_by(PrescriptionSnapshot.created_at.desc(), PrescriptionSnapshot.id.desc()).limit(2)))
    if snaps:
        prev = snaps[1] if len(snaps) == 2 else snaps[0]
        cur_items = snaps[0].items if len(snaps) == 2 else snapshot_items(active_medicines(db, user))
        changes = compare_items(prev.items, cur_items)
    ctx = ai.build_context([m.name for m in meds], report, summary, changes)
    result = ai.answer(body.message, ctx)
    db.add(ChatMessage(user_id=user.id, role="user", text=body.message))
    db.add(ChatMessage(user_id=user.id, role="ai", text=result["reply"], sources=result["sources"]))
    db.commit()
    return result


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
def clear_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for r in db.scalars(select(ChatMessage).where(ChatMessage.user_id == user.id)):
        db.delete(r)
    db.commit()
