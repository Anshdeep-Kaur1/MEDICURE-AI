"""Pure-Python medication safety engine (no web/DB imports, easy to unit test)."""
import re
from dataclasses import asdict, dataclass, field

from .knowledge_base import (BRANDS, CLASSES, DUPLICATE_CLASSES, EXTRA_KNOWN, FOOD_GROUPS, FOOD_RULES,
                             HIGH_RISK_DUPLICATES, RULES, SYNONYMS)

LEVEL_RANK = {"High": 0, "Caution": 1, "Info": 2}
PENALTY = {"High": 25, "Caution": 10, "Info": 3}

# ---------------------------------------------------------------- ingredient resolution
KNOWN_INGREDIENTS = set(EXTRA_KNOWN)
for _members in CLASSES.values():
    KNOWN_INGREDIENTS |= _members
for _ings in BRANDS.values():
    KNOWN_INGREDIENTS |= set(_ings)
KNOWN_INGREDIENTS |= set(FOOD_RULES) | set(SYNONYMS.values())


def _alt(words):
    return "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))


_SYN_RE = re.compile(r"\b(" + _alt(SYNONYMS) + r")\b")
_ING_RE = re.compile(r"\b(" + _alt(KNOWN_INGREDIENTS) + r")\b")
_BRAND_RE = re.compile(r"\b(" + _alt(BRANDS) + r")\b")


def _clean(text: str) -> str:
    text = re.sub(r"[^a-z0-9\s\-]", " ", (text or "").lower())
    text = _SYN_RE.sub(lambda m: SYNONYMS[m.group(1)], text)
    return re.sub(r"\s+", " ", text).strip()


def _extract(text: str) -> list[str]:
    found: list[str] = []
    for b in _BRAND_RE.findall(text):
        found += BRANDS[b]
    found += _ING_RE.findall(text)
    return list(dict.fromkeys(found))


def resolve_ingredients(name: str, ingredient: str | None = None) -> tuple[list[str], bool]:
    """Returns (ingredients, recognized). Unknown user-typed ingredients are kept literally
    (so duplicates can still be detected) but recognized=False."""
    if ingredient and ingredient.strip():
        ings = _extract(_clean(ingredient))
        if ings:
            return ings, True
        parts = [p.strip() for p in re.split(r"[+,/&]", _clean(ingredient)) if p.strip()]
        from_name = _extract(_clean(name))
        return (from_name or parts), bool(from_name)
    ings = _extract(_clean(name))
    return ings, bool(ings)


def known_names() -> list[str]:
    return sorted(set(BRANDS) | KNOWN_INGREDIENTS)


def _matches(token: str, ingredients: list[str]) -> list[str]:
    if token.startswith("class:"):
        members = CLASSES[token[6:]]
        return [i for i in ingredients if i in members]
    return [i for i in ingredients if i == token]


# ---------------------------------------------------------------- data classes
@dataclass
class MedItem:
    name: str
    id: int | None = None
    ingredient: str | None = None
    dose: str | None = None
    time: str | None = None  # "HH:MM"
    food: str = "any"
    ingredients: list = field(default_factory=list, init=False)
    recognized: bool = field(default=False, init=False)

    def __post_init__(self):
        self.ingredients, self.recognized = resolve_ingredients(self.name, self.ingredient)


@dataclass
class Warning_:
    key: str
    id: str
    level: str
    type: str  # interaction | duplicate | timing | food
    title: str
    pair: str
    medicines: list
    medicine_ids: list
    reason: str
    effect: str
    action: str
    source: str

    def to_dict(self) -> dict:
        return asdict(self)


def _minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _gap_hours(t1: str, t2: str) -> float:
    d = abs(_minutes(t1) - _minutes(t2))
    return min(d, 1440 - d) / 60


def _mk(kind, rule_id, level, title, meds, reason, effect, action, source) -> Warning_:
    names = sorted(m.name.strip().lower() for m in meds)
    key = f"{kind}:{rule_id}:{'+'.join(names)}"
    return Warning_(key=key, id=key, level=level, type=kind, title=title,
                    pair=" + ".join(m.name for m in meds) if len(meds) > 1 else f"{meds[0].name} + Meal schedule",
                    medicines=[m.name for m in meds], medicine_ids=[m.id for m in meds],
                    reason=reason, effect=effect, action=action, source=source)


# ---------------------------------------------------------------- checks
def _pair_warnings(m1: MedItem, m2: MedItem) -> list[Warning_]:
    out: list[Warning_] = []

    for rule in RULES:
        a1, b2 = _matches(rule["a"], m1.ingredients), _matches(rule["b"], m2.ingredients)
        a2, b1 = _matches(rule["a"], m2.ingredients), _matches(rule["b"], m1.ingredients)
        if not ((a1 and b2) or (a2 and b1)):
            continue
        level, title = rule["level"], rule["title"]
        reason, effect, action = rule["reason"], rule["effect"], rule["action"]
        kind, source = "interaction", "MEDIGUARD curated knowledge base (interaction rule)"
        if "sep" in rule:
            kind, source = "timing", "MEDIGUARD curated knowledge base (spacing rule)"
            if not (m1.time and m2.time):
                level, title = "Info", "Spacing needed - set schedule times"
                effect += " Add schedule times for both medicines so MEDIGUARD can check the spacing."
            elif _gap_hours(m1.time, m2.time) >= rule["sep"]:
                continue  # already spaced far enough apart
            else:
                effect += f" Their scheduled times are only {_gap_hours(m1.time, m2.time):.1f} hours apart."
        out.append(_mk(kind, rule["id"], level, title, [m1, m2], reason, effect, action, source))

    shared = sorted(set(m1.ingredients) & set(m2.ingredients))
    if shared:
        high = any(s in HIGH_RISK_DUPLICATES for s in shared)
        out.append(_mk(
            "duplicate", "same-ingredient", "High" if high else "Caution", "Duplicate active ingredient",
            [m1, m2],
            f"Both medicines appear to contain the same active ingredient: {', '.join(shared)}.",
            "Taking duplicate ingredients can increase total exposure and the risk of side effects or overdose.",
            "Check the ingredient labels and confirm with your doctor or pharmacist that you should take both.",
            "Medication safety rules (duplicate ingredient check)"))

    for cls, label in DUPLICATE_CLASSES.items():
        i1, i2 = set(_matches("class:" + cls, m1.ingredients)), set(_matches("class:" + cls, m2.ingredients))
        if i1 and i2 and not (i1 & i2):
            out.append(_mk(
                "duplicate", f"class-{cls}", "Caution", f"Multiple {label}", [m1, m2],
                f"Two different medicines from the same group ({label}) were found.",
                "Using more than one medicine of the same type usually adds side-effect risk without extra benefit.",
                "Ask your doctor or pharmacist whether you need both.",
                "Medication safety rules (therapeutic duplication check)"))
    return out


def _food_warnings(m: MedItem) -> list[Warning_]:
    user_group = FOOD_GROUPS.get(m.food)
    if not user_group:
        return []
    for ing in m.ingredients:
        rule = FOOD_RULES.get(ing)
        if rule and rule[0] != user_group:
            return [_mk("food", f"food-{ing}", "Info", "Food timing consideration", [m],
                        f"{m.name} ({ing}) is scheduled '{m.food.replace('_', ' ')}', which differs from its usual instruction.",
                        rule[1], "Follow the instructions given by your doctor or on the label.",
                        "Medication instructions (food timing)")]
    return []


def evaluate(meds: list[MedItem]) -> dict:
    warnings: list[Warning_] = []
    for i in range(len(meds)):
        for j in range(i + 1, len(meds)):
            warnings += _pair_warnings(meds[i], meds[j])
    for m in meds:
        warnings += _food_warnings(m)
    unique = {w.key: w for w in warnings}
    ordered = sorted(unique.values(), key=lambda w: (LEVEL_RANK[w.level], w.title, w.key))
    unverified = [m.name for m in meds if not m.recognized]
    n = len(meds)
    return {"warnings": [w.to_dict() for w in ordered], "unverified": unverified,
            "pairs_checked": n * (n - 1) // 2}


def summarize(report: dict) -> dict:
    ws = report["warnings"]
    counts = {lvl: sum(1 for w in ws if w["level"] == lvl) for lvl in LEVEL_RANK}
    score = max(0, 100 - sum(PENALTY[w["level"]] for w in ws))
    if counts["High"]:
        status, message = "High risk", f"{counts['High']} high-priority finding(s) need professional review."
    elif counts["Caution"]:
        status, message = "Needs review", f"No high-risk interaction detected. {counts['Caution']} item(s) need your attention."
    elif counts["Info"]:
        status, message = "Safe", f"No interaction detected in the checked rules. {counts['Info']} informational note(s)."
    else:
        status, message = "Safe", "No interaction detected in the checked rules."
    label = "Good Safety Status" if score >= 85 else "Moderate - review recommended" if score >= 60 else "Attention needed"
    note = None
    if report["unverified"]:
        note = ("MEDIGUARD has no data for: " + ", ".join(report["unverified"]) +
                ". A missing warning does not mean a medicine is safe - verify these with a pharmacist.")
    return {"score": score, "max_score": 100, "status": status, "label": label, "message": message,
            "high": counts["High"], "caution": counts["Caution"], "info": counts["Info"],
            "total": len(ws), "coverage_note": note}


def simulate(current: list[MedItem], candidate: MedItem) -> dict:
    before = {w["key"] for w in evaluate(current)["warnings"]}
    after_report = evaluate(current + [candidate])
    new = [w for w in after_report["warnings"] if w["key"] not in before]
    inter = sum(1 for w in new if w["type"] == "interaction")
    dup = sum(1 for w in new if w["type"] == "duplicate")
    timing = sum(1 for w in new if w["type"] in ("timing", "food"))
    if new:
        top = new[0]
        explanation = (f"Adding {candidate.name} may introduce {len(new)} item(s) to review. Most significant: "
                       f"{top['title']} ({top['pair']}). {top['effect']} Verify with trusted medical information and "
                       "discuss with a qualified healthcare professional before making any medication change.")
    elif not candidate.recognized:
        explanation = (f"No conflicts were found, but MEDIGUARD has no data for {candidate.name}, so this result is "
                       "incomplete. Ask a pharmacist to check it against your current medicines.")
    else:
        explanation = (f"No new interactions, duplicate ingredients or timing issues were found for {candidate.name} "
                       "in MEDIGUARD's current rules. This is not a guarantee of safety - confirm with a pharmacist.")
    return {"medicine": candidate.name, "recognized": candidate.recognized, "ingredients": candidate.ingredients,
            "potential_interactions": inter, "duplicate_ingredients": dup, "timing_considerations": timing,
            "items_to_review": len(new), "new_warnings": new, "explanation": explanation,
            "result": "Review required" if new else "No new findings"}


# ---------------------------------------------------------------- prescription comparison
def _items(raw: list[dict]) -> list[MedItem]:
    return [MedItem(name=i["name"], ingredient=i.get("ingredient"), dose=i.get("dose"),
                        time=i.get("time"), food=i.get("food") or "any") for i in raw]


def _norm(s: str | None) -> str:
    return (s or "").strip().lower()


def compare_items(prev: list[dict], cur: list[dict]) -> dict:
    pm, cm = {_norm(i["name"]): i for i in prev}, {_norm(i["name"]): i for i in cur}
    rows = []
    for key in list(dict.fromkeys(list(cm) + list(pm))):
        p, c = pm.get(key), cm.get(key)
        if p and not c:
            rows.append({"medicine": p["name"], "previous": p.get("dose") or "Active", "current": None,
                         "change": "Removed"})
        elif c and not p:
            rows.append({"medicine": c["name"], "previous": None, "current": c.get("dose") or "Active",
                         "change": "Added"})
        elif _norm(p.get("dose")) != _norm(c.get("dose")):
            rows.append({"medicine": c["name"], "previous": p.get("dose") or "-", "current": c.get("dose") or "-",
                         "change": "Dose changed"})
        elif _norm(p.get("time")) != _norm(c.get("time")):
            rows.append({"medicine": c["name"], "previous": p.get("time") or "-", "current": c.get("time") or "-",
                         "change": "Schedule changed"})
        else:
            rows.append({"medicine": c["name"], "previous": p.get("dose") or "Active",
                         "current": c.get("dose") or "Active", "change": "No change"})
    prev_keys = {w["key"] for w in evaluate(_items(prev))["warnings"]}
    new_flags = [w for w in evaluate(_items(cur))["warnings"] if w["key"] not in prev_keys]
    count = lambda label: sum(1 for r in rows if r["change"] == label)  # noqa: E731
    return {"changes": rows,
            "summary": {"added": count("Added"), "removed": count("Removed"), "dose_changed": count("Dose changed"),
                        "schedule_changed": count("Schedule changed"), "unchanged": count("No change"),
                        "new_safety_flags": len(new_flags)},
            "new_safety_flags": new_flags}
