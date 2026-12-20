import pandas as pd

from utils.analytics import (band_summary, completion_vs_marks, correlation_summary,
                             department_stats, insights, trend_line)

DF = pd.read_csv(__import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "sample_students.csv")


def test_correlations_are_sensible_on_real_data():
    c = correlation_summary(DF).set_index("feature")
    assert c.loc["internal_marks", "r"] > 0.6
    assert c.loc["attendance_pct", "r"] > 0.3
    assert (c["r"].abs() <= 1).all()


def test_small_data_returns_empty_or_message():
    assert correlation_summary(DF.head(5)).empty
    assert insights(DF.head(5)) == ["Not enough records yet for reliable insights."]
    assert trend_line(DF["attendance_pct"].head(3), DF["final_marks"].head(3)) is None


def test_trend_line_slope_positive():
    xs, ys = trend_line(DF["attendance_pct"], DF["final_marks"])
    assert ys[1] > ys[0]


def test_group_summaries():
    comp = completion_vs_marks(DF)
    assert comp["avg_marks"].iloc[-1] > comp["avg_marks"].iloc[0]       # more completed, higher marks
    bands = band_summary(DF, "attendance_pct", [0, 60, 75, 90, 100])
    assert bands["students"].sum() == len(DF)
    stats = department_stats(DF)
    assert stats["students"].sum() == len(DF) and stats["pass_rate"].between(0, 100).all()


def test_insights_mention_data_and_caveat():
    out = insights(DF)
    assert any("pass rate" in s for s in out) and "not proof" in out[-1]
