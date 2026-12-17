"""Grounded assistant: answers are built from the user's own safety findings + the curated knowledge base.
If GEMINI_API_KEY is set, Gemini rewrites the answer in simple language, but ONLY from that context."""
import logging
import re

from .config import settings

log = logging.getLogger("mediguard.assistant")

EMERGENCY = re.compile(r"overdos|poison|can'?t breathe|cannot breathe|chest pain|swollen (face|throat|tongue)|"
                       r"anaphyla|unconscious|seizure|suicid|kill myself|self[- ]harm", re.I)
EMERGENCY_TEXT = ("If this is an emergency, or you think you or someone else may have taken too much medicine or is "
                  "having severe symptoms, call your local emergency number now (112 in India) or go to the nearest "
                  "hospital. ")
CLOSING = " Please confirm any medication decision with a doctor or pharmacist."


def _intent(msg: str) -> str:
    m = msg.lower()
    if any(k in m for k in ("changed", "change in", "prescription", "compare", "history")):
        return "changes"
    if any(k in m for k in ("graph", "connected", "relationship")):
        return "graph"
    if any(k in m for k in ("verify", "confirm", "sure", "scan", "ocr")):
        return "verify"
    if any(k in m for k in ("warning", "why", "alert", "interaction", "risk", "safe")):
        return "warnings"
    return "general"


def build_context(meds: list[str], report: dict, summary: dict, changes: dict | None) -> dict:
    return {"medicines": meds, "warnings": report["warnings"], "unverified": report["unverified"],
            "summary": summary, "changes": changes}


def rule_based_answer(message: str, ctx: dict) -> tuple[str, list[str]]:
    intent = _intent(message)
    ws, sources = ctx["warnings"], []
    if not ctx["medicines"]:
        return ("You haven't added any medicines yet. Add your medicines (or scan them) and I can explain any "
                "safety findings in simple language." + CLOSING, [])
    if intent == "changes":
        ch = ctx.get("changes")
        if not ch:
            return "Save at least one prescription snapshot in History so I can explain what changed." + CLOSING, []
        s = ch["summary"]
        text = (f"Compared with your earlier prescription: {s['added']} added, {s['removed']} removed, "
                f"{s['dose_changed']} dose change(s), {s['new_safety_flags']} new safety flag(s).")
        if ch["new_safety_flags"]:
            f0 = ch["new_safety_flags"][0]
            text += f" The new finding to review: {f0['title']} ({f0['pair']}). {f0['effect']}"
            sources.append(f0["source"])
        return text + CLOSING, sources
    if intent == "verify":
        if ctx["unverified"]:
            return ("MEDIGUARD has no data for: " + ", ".join(ctx["unverified"]) + ". Please check the label or ask a "
                    "pharmacist, because missing data means the safety check is incomplete." + CLOSING, [])
        return ("All your medicines were recognised by MEDIGUARD's knowledge base. Still double-check names and doses "
                "against your prescription, especially for scanned medicines." + CLOSING, [])
    if not ws:
        text = "I found no interactions, duplicate ingredients or timing issues in the rules MEDIGUARD checks."
        if ctx["unverified"]:
            text += " Note that I have no data for " + ", ".join(ctx["unverified"]) + ", so the check is incomplete."
        return text + " This is not a guarantee of safety." + CLOSING, []
    top = ws[:3]
    parts = []
    for w in top:
        parts.append(f"[{w['level']}] {w['title']} - {w['pair']}: {w['reason']} Why it matters: {w['effect']}")
        sources.append(w["source"])
    extra = f" ({len(ws) - 3} more finding(s) are listed on the Warnings page.)" if len(ws) > 3 else ""
    return " ".join(parts) + extra + CLOSING, list(dict.fromkeys(sources))


def _gemini(message: str, ctx: dict) -> str | None:
    if not settings.GEMINI_API_KEY:
        return None
    system = ("You are MEDIGUARD AI, a medication safety explainer. Use ONLY the JSON context provided. If the answer is "
              "not in the context, say you don't have that information. Never recommend starting, stopping or changing a "
              "dose; never diagnose. Use simple language, max 120 words, and end by advising confirmation with a doctor "
              "or pharmacist.")
    body = {"system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": f"CONTEXT:\n{ctx}\n\nQUESTION:\n{message}"}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 400}}
    try:
        import httpx
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent",
                       headers={"x-goog-api-key": settings.GEMINI_API_KEY, "Content-Type": "application/json"},
                       json=body, timeout=20)
        r.raise_for_status()
        parts = r.json()["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except Exception as exc:  # network, quota, bad model name, blocked content...
        log.warning("Gemini call failed, using rule-based answer: %s", exc)
        return None


def answer(message: str, ctx: dict) -> dict:
    prefix = EMERGENCY_TEXT if EMERGENCY.search(message) else ""
    base, sources = rule_based_answer(message, ctx)
    llm = _gemini(message, ctx)
    return {"reply": prefix + (llm or base), "mode": "gemini" if llm else "rules", "grounded": True,
            "sources": sources, "emergency": bool(prefix)}
