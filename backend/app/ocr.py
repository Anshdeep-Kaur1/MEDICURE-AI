"""Optional PaddleOCR wrapper + fuzzy medicine-name matching."""
import os
import re
import tempfile
from difflib import SequenceMatcher

from . import safety_engine as eng

_ocr = None


class OCRUnavailable(RuntimeError):
    pass


def _get_ocr():
    global _ocr
    if _ocr is None:
        try:
            from paddleocr import PaddleOCR  # heavy optional dependency
        except Exception as exc:
            raise OCRUnavailable("PaddleOCR is not installed on the server.") from exc
        _ocr = PaddleOCR(lang="en")
    return _ocr


def extract_lines(image_bytes: bytes, suffix: str = ".png") -> list[tuple[str, float]]:
    """Returns [(text, confidence 0..1)]. Handles both PaddleOCR 2.x and 3.x result formats."""
    ocr = _get_ocr()
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(image_bytes)
        lines: list[tuple[str, float]] = []
        if hasattr(ocr, "predict"):  # 3.x
            for res in ocr.predict(path):
                data = res if isinstance(res, dict) else getattr(res, "json", {}).get("res", {})
                data = data.get("res", data) if isinstance(data, dict) else {}
                for t, s in zip(data.get("rec_texts", []), data.get("rec_scores", [])):
                    lines.append((str(t), float(s)))
        else:  # 2.x
            for page in ocr.ocr(path) or []:
                for item in page or []:
                    text, score = item[1]
                    lines.append((str(text), float(score)))
        return lines
    except OCRUnavailable:
        raise
    except Exception as exc:
        raise OCRUnavailable(f"OCR failed: {exc}") from exc
    finally:
        os.unlink(path)


_VOCAB = eng.known_names()
_STRENGTH = re.compile(r"(\d+(?:\.\d+)?)\s*(mg|mcg|g|ml|iu)\b", re.I)
_FORMS = {"tablet": "Tablet", "tablets": "Tablet", "tab": "Tablet", "capsule": "Capsule", "capsules": "Capsule",
          "cap": "Capsule", "syrup": "Syrup", "injection": "Injection", "inj": "Injection"}
CONFIDENT = 0.85


def _best_matches(word: str, n: int = 3) -> list[tuple[str, float]]:
    scored = [(v, SequenceMatcher(None, word, v).ratio()) for v in _VOCAB if abs(len(v) - len(word)) <= 4]
    return sorted(scored, key=lambda x: -x[1])[:n]


def match_line(text: str, ocr_conf: float = 1.0) -> dict | None:
    words = re.findall(r"[a-z]{3,}", text.lower())
    best_word, best = None, []
    for w in words:
        if w in _FORMS or w in ("mg", "mcg"):
            continue
        cand = _best_matches(w)
        if cand and (not best or cand[0][1] > best[0][1]):
            best_word, best = w, cand
    if not best or best[0][1] < 0.6:
        return None
    name, ratio = best[0]
    confidence = round(min(1.0, ratio * ocr_conf), 2)
    exact = best_word == name
    strength = _STRENGTH.search(text)
    form = next((_FORMS[w] for w in words if w in _FORMS), None)
    ings, _ = eng.resolve_ingredients(name)
    return {"raw_text": text.strip(), "detected_word": best_word, "matched_name": name.title(),
            "ingredients": ings, "dose": f"{strength.group(1)} {strength.group(2).lower()}" if strength else None,
            "form": form, "confidence": confidence,
            "match_type": "exact" if exact else "fuzzy",
            "needs_verification": (not exact) or confidence < CONFIDENT,
            "alternatives": [n.title() for n, r in best if r >= 0.7]}


def match_lines(lines: list[tuple[str, float]]) -> list[dict]:
    out, seen = [], set()
    for text, conf in lines:
        m = match_line(text, conf)
        if m and m["matched_name"] not in seen:
            seen.add(m["matched_name"])
            out.append(m)
    return sorted(out, key=lambda m: -m["confidence"])
