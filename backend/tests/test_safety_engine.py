from app.safety_engine import MedItem as M, compare_items, evaluate, simulate, summarize


def titles(meds):
    return [w["title"] for w in evaluate(meds)["warnings"]]


def test_demo_profile_is_clean():
    r = evaluate([M("Metformin", time="08:00"), M("Atorvastatin", time="21:00"), M("Amlodipine", time="08:00")])
    assert r["warnings"] == [] and r["unverified"] == []
    assert summarize(r)["status"] == "Safe" and summarize(r)["score"] == 100


def test_brand_duplicate_paracetamol_is_high():
    ws = evaluate([M("Dolo 650"), M("Combiflam")])["warnings"]
    assert len(ws) == 1 and ws[0]["type"] == "duplicate" and ws[0]["level"] == "High"


def test_custom_ingredient_duplicate():
    r = evaluate([M("Medicine A", ingredient="Ingredient A"), M("Medicine D", ingredient="Ingredient A")])
    assert [w["type"] for w in r["warnings"]] == ["duplicate"]
    assert set(r["unverified"]) == {"Medicine A", "Medicine D"}


def test_bleeding_interaction():
    ws = evaluate([M("Warfarin"), M("Brufen 400")])["warnings"]
    assert ws[0]["level"] == "High" and ws[0]["title"] == "Increased bleeding risk"


def test_spacing_rule_only_fires_when_close():
    close = evaluate([M("Thyronorm 50", time="07:00"), M("Shelcal", time="08:00")])["warnings"]
    far = evaluate([M("Thyronorm 50", time="07:00"), M("Shelcal", time="14:00")])["warnings"]
    assert close and close[0]["type"] == "timing" and far == []


def test_spacing_without_times_is_info():
    ws = evaluate([M("Levothyroxine"), M("Calcium")])["warnings"]
    assert ws[0]["level"] == "Info"


def test_food_rule():
    ws = evaluate([M("Levothyroxine", food="after_food")])["warnings"]
    assert ws[0]["type"] == "food"
    assert evaluate([M("Levothyroxine", food="empty_stomach")])["warnings"] == []


def test_same_class_duplication():
    assert titles([M("Ibuprofen"), M("Diclofenac")]) == ["Multiple NSAID pain relievers"]


def test_simulation_and_unknown_medicine_is_not_called_safe():
    s = simulate([M("Sertraline")], M("Tramadol"))
    assert s["items_to_review"] == 1 and s["result"] == "Review required"
    u = simulate([M("Metformin")], M("Mystery Pill"))
    assert u["items_to_review"] == 0 and "no data" in u["explanation"]


def test_score_decreases_with_risk():
    s = summarize(evaluate([M("Warfarin"), M("Ibuprofen"), M("Aspirin")]))
    assert s["status"] == "High risk" and s["score"] < 60


def test_compare_matches_history_screen():
    prev = [{"name": "Medicine A", "dose": "20 mg"}, {"name": "Medicine B"}, {"name": "Medicine D", "dose": "5 mg"}]
    cur = [{"name": "Medicine A", "dose": "40 mg"}, {"name": "Medicine B"}, {"name": "Warfarin", "dose": "5 mg"},
           {"name": "Brufen", "dose": "400 mg"}]
    r = compare_items(prev, cur)
    assert (r["summary"]["added"], r["summary"]["removed"], r["summary"]["dose_changed"],
            r["summary"]["new_safety_flags"]) == (2, 1, 1, 1)
