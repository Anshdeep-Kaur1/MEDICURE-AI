from fastapi.concurrency import run_in_threadpool
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from .. import ocr
from .. import safety_engine as eng
from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Medicine, Reminder, User
from ..schemas import ConfirmIn, MatchTextIn
from ..services import active_medicines, medicine_out, to_item

router = APIRouter(prefix="/scanner", tags=["Scanner"])
ALLOWED = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}
NOTE = "Uncertain OCR results must be confirmed before medication safety checks are treated as reliable."


@router.post("/analyze")
async def analyze(file: UploadFile = File(...), user: User = Depends(get_current_user)):
    """OCR a medicine strip / prescription image (PaddleOCR) and match names to the knowledge base."""
    if file.content_type not in ALLOWED:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Upload a PNG, JPG or WEBP image.")
    data = await file.read(settings.MAX_UPLOAD_BYTES + 1)
    if len(data) > settings.MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Image must be 5 MB or smaller.")
    if not data:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Empty file.")
    try:
        lines = await run_in_threadpool(ocr.extract_lines, data, ALLOWED[file.content_type])
    except ocr.OCRUnavailable as exc:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            f"{exc} Install paddlepaddle + paddleocr, or use POST /scanner/match-text.")
    results = ocr.match_lines(lines)
    return {"raw_lines": [{"text": t, "confidence": round(c, 2)} for t, c in lines], "results": results,
            "needs_verification": any(r["needs_verification"] for r in results), "note": NOTE}


@router.post("/match-text")
def match_text(body: MatchTextIn, user: User = Depends(get_current_user)):
    """Same matching step as /analyze but from text you already have (OCR done elsewhere, or testing)."""
    results = ocr.match_lines([(t, 1.0) for t in body.lines if t.strip()])
    return {"results": results, "needs_verification": any(r["needs_verification"] for r in results), "note": NOTE}


@router.post("/confirm", status_code=status.HTTP_201_CREATED)
def confirm(body: ConfirmIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Adds the medicines the user VERIFIED to their profile, then returns the resulting safety findings."""
    existing = {m.name.strip().lower() for m in active_medicines(db, user)}
    created, skipped = [], []
    for it in body.items:
        if it.name.strip().lower() in existing:
            skipped.append(it.name)
            continue
        m = Medicine(user_id=user.id, name=it.name.strip(), ingredient=it.ingredient, dose=it.dose, time=it.time,
                     food_instruction=it.food_instruction)
        db.add(m)
        db.flush()
        if it.time:
            db.add(Reminder(user_id=user.id, medicine_id=m.id, time=it.time, auto=True))
        existing.add(m.name.lower())
        created.append(m)
    db.commit()
    report = eng.evaluate([to_item(m) for m in active_medicines(db, user)])
    return {"created": [medicine_out(m) for m in created], "skipped_duplicates": skipped,
            "warnings": report["warnings"]}
