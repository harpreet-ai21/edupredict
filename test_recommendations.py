import pandas as pd

from ml.recommendation_engine import generate_recommendations as gen

BASE = dict(attendance_pct=85, internal_marks=65, assignments_completed=8, prev_sem_marks=65,
            study_hours=3, participation_score=6, assignment_score=70)


def ids(recs):
    return [r["rule_id"] for r in recs]


def test_each_rule_fires_on_its_weakness():
    assert "ATT_LOW" in ids(gen({**BASE, "attendance_pct": 65}))
    assert "ASSIGN_LOW" in ids(gen({**BASE, "assignments_completed": 4}))
    assert "INTERNAL_LOW" in ids(gen({**BASE, "internal_marks": 42}))
    assert "PREV_LOW" in ids(gen({**BASE, "prev_sem_marks": 45}))
    assert "STUDY_LOW" in ids(gen({**BASE, "study_hours": 1}))
    assert "PART_LOW" in ids(gen({**BASE, "participation_score": 2}))
    assert "DECLINE" in ids(gen({**BASE, "internal_marks": 52, "prev_sem_marks": 70}))


def test_good_student_gets_no_weakness_rules():
    assert ids(gen(BASE)) == ["ON_TRACK"]


def test_strong_student_gets_advanced_learning():
    strong = {**BASE, "internal_marks": 82, "attendance_pct": 94, "assignments_completed": 10}
    assert ids(gen(strong)) == ["STRONG"]


def test_priority_order_and_evidence_use_real_values():
    recs = gen({**BASE, "attendance_pct": 52, "study_hours": 1})
    assert recs[0]["rule_id"] == "ATT_LOW" and recs[0]["priority"] == 1
    assert "52%" in recs[0]["evidence"]
    assert [r["priority"] for r in recs] == sorted(r["priority"] for r in recs)


def test_weak_subject_rule_uses_subject_marks():
    sub = pd.DataFrame({"subject": ["Calculus", "Linear Algebra", "Numerical Methods"],
                        "internal_marks": [38, 72, 47]})
    recs = gen(BASE, subject_marks=sub)
    titles = [r["title"] for r in recs]
    assert "Extra practice: Calculus" in titles and "Extra practice: Numerical Methods" in titles
    assert "Extra practice: Linear Algebra" not in titles


def test_risk_category_adds_intervention_and_missing_data_is_skipped():
    assert "RISK_HIGH" in ids(gen(BASE, risk_category="High"))
    assert "RISK_HIGH" not in ids(gen(BASE, risk_category="Low"))
    recs = gen({"attendance_pct": float("nan"), "internal_marks": None})
    assert ids(recs) == ["ON_TRACK"]


def test_every_recommendation_is_labelled_rule_based():
    for r in gen({**BASE, "attendance_pct": 50, "internal_marks": 30}, "High"):
        assert r["source"] == "rule_based" and r["text"] and r["evidence"]
