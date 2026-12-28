"""Tests for the figure code, on a small synthetic panel (no real data needed)."""

import numpy as np
import pandas as pd
import pytest

from src.figures import charts, results, style

style.apply_style()


def synthetic_panel(periods=70):
    idx = pd.period_range("2005Q1", periods=periods, freq="Q")
    rng = np.random.default_rng(0)
    t = np.arange(periods)
    df = pd.DataFrame(index=idx)
    df["PCECC96"] = 100 * np.exp(0.005 * t + rng.normal(0, 0.003, periods))
    df["DSPIC96"] = 100 * np.exp(0.006 * t + rng.normal(0, 0.003, periods))
    df["real_REVOLSL"] = 100 * np.exp(0.002 * t + rng.normal(0, 0.01, periods))
    df["TDSP"] = 15 - 0.05 * t + rng.normal(0, 0.1, periods)
    df["CDSP"] = 7 - 0.02 * t + rng.normal(0, 0.05, periods)
    df["DRTSCLCC"] = rng.normal(0, 15, periods)
    groups = ["18_29", "30_39", "40_49", "50_59", "60_69", "70plus", "all"]
    for g in groups:
        df[f"age_cc_{g}"] = 6 + rng.normal(0, 0.5, periods).cumsum() * 0.1 + 4
    for q in range(1, 5):
        df[f"inc_q{q}"] = np.nan
    df.loc[df.index >= "2016Q1", [f"inc_q{q}" for q in range(1, 5)]] = rng.uniform(3, 9, (int((df.index >= '2016Q1').sum()), 4))
    df["lt_all"] = 3 + rng.normal(0, 0.2, periods)
    df["lt_all_ex_student"] = df["lt_all"] - 0.5
    df["pandemic"] = df.index.isin(pd.PeriodIndex(["2020Q2", "2020Q3", "2020Q4", "2021Q1", "2021Q2"], freq="Q")).astype(int)
    return df


@pytest.mark.parametrize("name", list(charts.CHARTS))
def test_every_chart_saves_a_png_and_returns_its_table(name, tmp_path):
    table = charts.CHARTS[name](synthetic_panel(), tmp_path)
    assert (tmp_path / f"{name}.png").stat().st_size > 5_000
    assert len(table) > 10 and table.index.name == "quarter"


def test_credit_vs_spending_excludes_pandemic_quarters_and_splits_into_terciles(tmp_path):
    table = charts.credit_vs_spending(synthetic_panel(), tmp_path)
    assert not {"2020Q2", "2020Q3", "2020Q4", "2021Q1", "2021Q2"} & set(table.index)
    counts = table["burden"].value_counts()
    assert counts.max() - counts.min() <= 1 and set(counts.index) == {"low", "middle", "high"}


def test_income_chart_uses_only_quarters_where_all_four_groups_exist(tmp_path):
    table = charts.delinquency_by_income(synthetic_panel(), tmp_path)
    assert table.index.min() == pd.Period("2016Q1") and table.notna().all().all()


def test_end_labels_are_skipped_when_they_would_crowd():
    fig, ax = style.plt.subplots()
    ax.set_ylim(0, 10)
    assert style.end_labels(ax, [("a", 1, 2.0), ("b", 1, 8.0)], dx=0.1) is True
    assert style.end_labels(ax, [("a", 1, 5.0), ("b", 1, 5.2)], dx=0.1) is False
    style.plt.close(fig)


def test_decimal_year_is_the_middle_of_the_quarter():
    x = style.decimal_year(pd.PeriodIndex(["2020Q1", "2020Q4"], freq="Q"))
    assert x == pytest.approx([2020.125, 2020.875])


def test_shade_pandemic_marks_one_band_for_one_run():
    panel = synthetic_panel()
    fig, ax = style.plt.subplots()
    handle = style.shade_pandemic(ax, panel)
    assert handle is not None and len(ax.patches) == 1
    style.plt.close(fig)


def test_income_gap_table_is_the_difference_and_the_ratio(tmp_path):
    t = results.income_gap(synthetic_panel(), tmp_path)
    assert (tmp_path / "fig9_income_gap.png").stat().st_size > 5_000
    assert np.allclose(t["gap_points"], t["inc_q1"] - t["inc_q4"], atol=0.002)
    assert np.allclose(t["ratio"], t["inc_q1"] / t["inc_q4"], atol=0.002)


def test_credit_effect_chart_recovers_a_planted_slope(tmp_path):
    """Delinquency rises by (0.03 + 0.1 * (burden - 1)) per 1% credit growth; the chart shows it per 10%."""
    rng = np.random.default_rng(0)
    idx = pd.MultiIndex.from_product([[f"S{i:02d}" for i in range(50)], range(2004, 2024)], names=["state", "year"])
    n = len(idx)
    d = pd.DataFrame({"credit_growth": rng.normal(3, 5, n), "burden_L1": rng.uniform(0.6, 1.6, n),
                      "income_growth": rng.normal(size=n), "d_dq_L1": rng.normal(size=n)}, index=idx)
    d["d_dq"] = d["credit_growth"] * (0.03 + 0.1 * (d["burden_L1"] - 1)) + rng.normal(scale=0.3, size=n)
    t = results.credit_effect_by_burden(d, tmp_path)
    assert (tmp_path / "fig8_credit_effect_by_debt.png").stat().st_size > 5_000
    x = t.index.values
    assert np.allclose(t["effect"], 0.3 + 1.0 * (x - 1), atol=0.12)
    assert (t["lo95"] < t["effect"]).all() and (t["effect"] < t["hi95"]).all()
