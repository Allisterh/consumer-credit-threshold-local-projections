"""Robustness checks on simulated data with known answers, and the rules that fill the table."""

import numpy as np
import pandas as pd
import pytest

from src.models import h1, robustness as rb


def fake_panel(n=400, same_quarter=0.0, next_quarter=0.0, seed=0):
    """Independent series, with spending responding to credit in the same and/or the next quarter."""
    rng = np.random.default_rng(seed)
    idx = pd.period_range("1930Q1", periods=n, freq="Q")
    credit = rng.normal(size=n)
    spend = rng.normal(scale=0.5, size=n) + same_quarter * credit
    spend[1:] += next_quarter * credit[:-1]
    level = lambda g: 100 * np.exp(np.cumsum(g) / 100)
    p = pd.DataFrame({
        "UNRATE": rng.normal(size=n), "DSPIC96": level(rng.normal(size=n)), "PCEPI": level(rng.normal(size=n)),
        "PCECC96": level(spend), "real_REVOLSL": level(credit), "TDSP": rng.normal(size=n),
        "FEDFUNDS": rng.normal(size=n), "pandemic": 0}, index=idx)
    p.iloc[200:205, p.columns.get_loc("pandemic")] = 1
    return p


def test_reversed_ordering_picks_up_a_same_quarter_effect():
    p = fake_panel(same_quarter=0.5)
    usual, reverse = h1.run_lp(p), h1.run_lp(p, credit_first=True)
    assert usual.loc[0, "response"] == 0.0                              # zero by the main ordering
    assert reverse.loc[0, "response"] == pytest.approx(0.5, abs=0.1)
    irf = h1.run_var(p, reps=20, credit_first=True)["irf"]
    assert irf.loc[0, "response"] == pytest.approx(0.5, abs=0.1)


def test_pandemic_dummies_remove_the_influence_of_those_quarters():
    p = fake_panel(next_quarter=0.4)
    wild = p.copy()
    wild.loc[wild["pandemic"] == 1, "UNRATE"] += 50                     # an outlier only in the flagged quarters
    v = h1.run_var(wild, reps=2, pandemic_dummies=True)
    assert v["irf"].loc[4, "response"] == pytest.approx(0.4, abs=0.12)
    assert v["k_per_equation"] == 1 + 7 * 4 + 5


def test_var_runs_without_any_pandemic_quarter():
    p = fake_panel(n=150)                                               # ends before the flagged quarters
    v = h1.run_var(p, reps=2)
    assert v["k_per_equation"] == 1 + 7 * 4


def test_swap_replaces_only_the_named_series():
    p = pd.DataFrame({"TDSP": [1.0], "CDSP": [2.0], "x": [3.0]})
    assert rb.swap(p, TDSP="CDSP").iloc[0].tolist() == [2.0, 2.0, 3.0] and p.loc[0, "TDSP"] == 1.0


def bands(lo, hi, n, k=42):
    return pd.DataFrame({"response": 0.1, "lo95": lo, "hi95": hi, "n": n, "k": k},
                        index=pd.RangeIndex(len(lo), name="h"))


def test_horizons_with_too_few_degrees_of_freedom_do_not_count():
    r = bands([0, 0.1, -1, -2, 0.1], [0, 1, 1, -0.5, 1], [60, 60, 60, 60, 51])
    assert rb.significant(r) == {1: 1, 3: -1}                           # h=4 has 9 degrees of freedom
    assert rb.last_estimable(r) == 3


def test_h1_split_finds_a_planted_change_in_2015():
    p = fake_panel(next_quarter=0.0)
    p.index = pd.period_range("1965Q1", periods=len(p), freq="Q")       # half the sample is after 2015
    late = p.index >= pd.Period("2015Q1", freq="Q")
    g = 100 * np.log(p["PCECC96"]).diff().fillna(0)
    credit = 100 * np.log(p["real_REVOLSL"]).diff().shift(1).fillna(0)
    p["PCECC96"] = 100 * np.exp((g + 0.6 * credit * late).cumsum() / 100)
    st = rb.split_2015(p)
    assert st.loc[1, "difference"] == pytest.approx(0.6, abs=0.2)   # sampling sd about 0.055
    assert rb.split_row(st)["versus_main"] == rb.DIFFERS


@pytest.mark.parametrize("p_boot,p_diff,diff,outcome,expected", [
    (0.40, 0.01, 0.5, "delinquency", "Same"),
    (0.05, 0.01, 0.5, "delinquency", "Differs: expected sign"),
    (0.05, 0.01, 0.5, "spending", "Differs: opposite sign"),
    (np.nan, 0.20, 0.5, "delinquency", "Same"),                         # no threshold test: 5% on the difference
    (np.nan, 0.04, -0.5, "delinquency", "Differs: opposite sign"),
])
def test_h2_rule(p_boot, p_diff, diff, outcome, expected):
    r = {"threshold": 12.0, "p_value": p_boot, "difference": diff, "p_difference": p_diff}
    assert rb.h2_row(outcome, "x", rb.PRE, r)["versus_main"] == expected


def test_p_value_format():
    assert rb._p(0.0004) == "< 0.001" and rb._p(0.0496) == "0.050" and rb._p(0.1646) == "0.16"
