from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..services import safety_for_user

router = APIRouter(tags=["Interaction Graph"])
EDGE_TYPE = {"interaction": "interaction", "duplicate": "ingredient", "timing": "timing"}
LEVEL_RANK = {"High": 0, "Caution": 1, "Info": 2}


@router.get("/graph")
def graph(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    meds, report, _ = safety_for_user(db, user)
    nodes = {m.id: {"id": m.id, "name": m.name, "dose": m.dose, "relationship_count": 0,
                    "highest_level": None, "notes": [], "connected_to": []} for m in meds}
    edges = []
    for w in report["warnings"]:
        ids = [i for i in w["medicine_ids"] if i in nodes]
        if len(ids) == 2:
            a, b = ids
            edges.append({"source": a, "target": b, "type": EDGE_TYPE.get(w["type"], "interaction"),
                          "level": w["level"], "warning_id": w["id"], "title": w["title"]})
            for x, y in ((a, b), (b, a)):
                nodes[x]["relationship_count"] += 1
                nodes[x]["connected_to"].append(nodes[y]["name"])
        elif len(ids) == 1:
            nodes[ids[0]]["notes"].append(w["title"])
        for i in ids:
            cur = nodes[i]["highest_level"]
            if cur is None or LEVEL_RANK[w["level"]] < LEVEL_RANK[cur]:
                nodes[i]["highest_level"] = w["level"]
    for n in nodes.values():
        names = list(dict.fromkeys(n["connected_to"]))
        n["explanation"] = (f"Connected with {' and '.join(names)}." if names
                            else "No relationships detected with your other medicines.")
        if n["notes"]:
            n["explanation"] += " Also: " + "; ".join(n["notes"]) + "."
    return {"nodes": list(nodes.values()), "edges": edges,
            "legend": {t: sum(1 for e in edges if e["type"] == t) for t in ("interaction", "ingredient", "timing")}}
