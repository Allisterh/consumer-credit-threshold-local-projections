"""Step 20: every robustness check in one table.  python -m src.models.robustness

Runs the pre-registered checks for H1 and H2 that no earlier step ran (details fixed in the amendment
of 2026-12-28), reads the results of the checks run in earlier steps, and writes
  outputs/tables/robustness_h1.csv, robustness_h2.csv   every estimate from the new checks
  outputs/tables/robustness.csv, robustness.md          the combined table

The last column is filled in by fixed rules, never by hand. No check can change a verdict.
Run `make h1`, `h2`, `h3` and `python -m src.models.h2b`, `python -m src.models.h3 --h3b` first.
"""

from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from src.config import PATHS, spec
from src.models import h2, lp, threshold as th
from src.models.h1 import build_system, load_panel, run_lp, run_var

MIN_DOF = 10
SPLIT = "2015Q1"
SPLIT_HORIZONS = [1, 2, 3, 4, 20]
SAME, DIFFERS = "Same", "Differs"
PRE, AMEND, POST = "Pre-registered", "Amendment", "Post-hoc"


# ---- H1 ------------------------------------------------------------------------------------------
def significant(res: pd.DataFrame) -> dict[int, int]:
    """{horizon: sign} for horizons 1+ whose 95% band excludes zero, skipping those with too few
    residual degrees of freedom (local projections only; the VAR has one fit for all horizons)."""
    r = res.loc[1:]
    if {"n", "k"} <= set(r.columns):
        r = r[r["n"] - r["k"] >= MIN_DOF]
    return {int(h): (1 if row["lo95"] > 0 else -1) for h, row in r.iterrows() if row["lo95"] > 0 or row["hi95"] < 0}


def last_estimable(res: pd.DataFrame) -> int:
    ok = res[(res["n"] - res["k"]) >= MIN_DOF]
    return int(ok.index.max()) if len(ok) else -1


def swap(panel: pd.DataFrame, **columns: str) -> pd.DataFrame:
    """A panel in which a model variable is replaced by another series: swap(p, TDSP="CDSP")."""
    return panel.assign(**{old: panel[new] for old, new in columns.items()})


def h1_cases(panel: pd.DataFrame) -> dict[str, dict]:
    """name -> panel and options for the projections (lp) and the VAR (var)."""
    before_2020 = panel[panel.index <= pd.Period("2019Q4", freq="Q")]
    return {
        "Without the pandemic quarters": dict(panel=panel, lp={"drop_pandemic": True}, var={"pandemic_dummies": True}),
        "Sample ends in 2019": dict(panel=before_2020),
        "Credit ordered before spending": dict(panel=panel, lp={"credit_first": True}, var={"credit_first": True}),
        "Consumer debt-service ratio": dict(panel=swap(panel, TDSP="CDSP")),
        "Durables spending": dict(panel=swap(panel, PCECC96="PCDGCC96")),
        "Total instead of revolving credit": dict(panel=swap(panel, real_REVOLSL="real_TOTALSL")),
        "2 lags": dict(panel=panel, lp={"lags": 2}, var={"lags": 2}),
        "6 lags": dict(panel=panel, lp={"lags": 6}, var={"lags": 6}),
    }


def split_2015(panel: pd.DataFrame) -> pd.DataFrame:
    """H1 projections with the credit shock's effect allowed to differ from 2015Q1 on."""
    cfg = spec()["local_projections"]
    system = build_system(panel)
    late = pd.Series((panel.index >= pd.Period(SPLIT, freq="Q")).astype(float), index=panel.index)
    before = ["unemployment", "income_growth", "inflation", "spending_growth"]
    return lp.project_state(100 * np.log(panel["PCECC96"]), system["credit_growth"], late, system[before], system,
                            horizons=cfg["horizons"], lags=cfg["lags"], flag=panel["pandemic"])


def run_h1(panel: pd.DataFrame, reps: int | None = None, only: str | None = None) -> pd.DataFrame:
    parts = []
    for name, c in h1_cases(panel).items():
        if only not in (None, name):
            continue
        a = run_lp(c["panel"], **c.get("lp", {}))
        v = run_var(c["panel"], reps=reps, **c.get("var", {}))
        irf = v["irf"].assign(max_eigenvalue=v["max_eigenvalue"])
        parts += [a.assign(check=name, model="LP"), irf.assign(check=name, model="VAR")]
    return pd.concat(parts).reset_index().set_index(["check", "model", "h"])


def _quarters(sig: dict[int, int]) -> str:
    if not sig:
        return "none"
    return ", ".join(f"Q{h} ({'+' if s > 0 else '−'})" for h, s in sig.items())


def h1_row(check: str, timing: str, a: pd.DataFrame, v: pd.DataFrame) -> dict:
    sa, sv = significant(a), significant(v)
    end = last_estimable(a)
    cut = f" (estimable to Q{end})" if end < 20 else ""
    shown = f"LP Q4: {_num(a.loc[4, 'response'])}, " if end >= 4 else ""
    unstable = ", VAR unstable" if "max_eigenvalue" in v and v["max_eigenvalue"].iloc[0] >= 1 else ""
    return dict(hypothesis="H1", check=check, timing=timing,
                result=f"{shown}VAR Q4: {_num(v.loc[4, 'response'])}. Significant quarters: LP {_quarters(sa)}{cut}; "
                       f"VAR {_quarters(sv)}{unstable}",
                versus_main=DIFFERS if sa or sv else SAME)


# ---- H2 ------------------------------------------------------------------------------------------
def h2_equation(panel: pd.DataFrame, outcome: str, lags: int = 1) -> tuple[pd.Series, pd.DataFrame, pd.DataFrame]:
    """The H2 equation, with `lags` lags of the outcome as controls."""
    y, Xs, Xf = h2.equation(panel, outcome)
    for k in range(2, lags + 1):
        Xf[f"outcome_L{k}"] = y.shift(k)
    return y, Xs, Xf


def h2_fit(panel: pd.DataFrame, outcome: str, keep=None, lags: int = 1, reps: int | None = None) -> dict:
    cfg = spec()["threshold"]
    y, Xs, Xf = h2_equation(panel, outcome, lags)
    q = h2.burden(panel)
    if keep is not None:
        y, Xs, Xf, q = y[keep], Xs[keep], Xf[keep], q[keep]
    if Xf["pandemic"].nunique() < 2:
        Xf = Xf.drop(columns="pandemic")
    return th.fit(y, Xs, Xf, q, cfg["trim"], cfg["bootstrap_reps"] if reps is None else reps, focus="credit_growth")


def h2_cases(panel: pd.DataFrame, outcome: str) -> dict[str, dict]:
    at = lambda q: pd.Period(q, freq="Q")
    cases = {
        "Without the pandemic quarters": dict(panel=panel, keep=(panel["pandemic"] == 0).values),
        "Sample ends in 2019": dict(panel=panel, keep=panel.index <= at("2019Q4")),
        "Consumer debt-service ratio": dict(panel=swap(panel, TDSP="CDSP")),
        "Total instead of revolving credit": dict(panel=swap(panel, real_REVOLSL="real_TOTALSL")),
        "2 lags of the outcome": dict(panel=panel, lags=2),
        "6 lags of the outcome": dict(panel=panel, lags=6),
        "Before 2015 only": dict(panel=panel, keep=panel.index < at(SPLIT)),
        "From 2015 only": dict(panel=panel, keep=panel.index >= at(SPLIT)),
    }
    if outcome == "spending":
        cases["Durables spending"] = dict(panel=swap(panel, PCECC96="PCDGCC96"))
    else:
        cases["30+ days late instead of 90+"] = dict(panel=swap(panel, lt_all_ex_student="lt30_all_ex_student"))
    return cases


def median_split(panel: pd.DataFrame, outcome: str) -> dict:
    y, Xs, Xf = h2.equation(panel, outcome)
    q = h2.burden(panel)
    used = pd.concat([y, Xs, Xf, q.rename("q")], axis=1).dropna()["q"]
    gamma = float(used.median())
    return {"threshold": gamma, "p_value": np.nan, **th.split_difference(y, Xs, Xf, q, gamma, "credit_growth")}


MEDIAN = "Split at the median burden"


def run_h2(panel: pd.DataFrame, outcome: str, reps: int | None = None, only: str | None = None) -> pd.DataFrame:
    keys = ["threshold", "p_value", "n_low", "n_high", "coef_low", "coef_high", "difference", "p_difference"]
    rows = []
    cases = {k: c for k, c in h2_cases(panel, outcome).items() if only in (None, k)}
    results = {name: h2_fit(outcome=outcome, reps=reps, **c) for name, c in cases.items()}
    if only in (None, MEDIAN):
        results[MEDIAN] = median_split(panel, outcome)
    rows += [{"outcome": outcome, "check": name, **{k: r.get(k) for k in keys}} for name, r in results.items()]
    return pd.DataFrame(rows).set_index(["outcome", "check"])


def h2_row(outcome: str, check: str, timing: str, r) -> dict:
    """Same if no threshold is found (bootstrap p > 0.10) or, with no threshold test, if the regimes do not differ (5%)."""
    tested = pd.notna(r["p_value"])
    found = r["p_value"] <= spec()["inference"]["threshold_null_pvalue"] if tested else r["p_difference"] <= spec()["inference"]["alpha"]
    sign = "expected" if np.sign(r["difference"]) == h2.EXPECTED_SIGN[outcome] else "opposite"
    text = (f"threshold {_num(r['threshold'])}, bootstrap {_peq(r['p_value'])}; " if tested else "") + \
           f"difference in credit's effect {_num(r['difference'], 3)} ({_peq(r['p_difference'])})"
    return dict(hypothesis=f"H2, {outcome}", check=check, timing=timing, result=text[0].upper() + text[1:],
                versus_main=f"{DIFFERS}: {sign} sign" if found else SAME)


# ---- Checks run in earlier steps -----------------------------------------------------------------
def _num(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace("-", "−")


def _p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}" if p < 0.10 else f"{p:.2f}"


def _peq(p: float) -> str:
    return f"p {_p(p)}" if p < 0.001 else f"p = {_p(p)}"


def _read(name: str, **kw) -> pd.DataFrame:
    path = PATHS["tables"] / f"{name}.csv"
    if not path.exists():
        raise SystemExit(f"{path.name} is missing. Run `make h1 h2 h3`, `python -m src.models.h2b` and "
                         "`python -m src.models.h3 --h3b` first.")
    return pd.read_csv(path, **kw)


def earlier_h1() -> list[dict]:
    h = dict(index_col="h")
    rows = [h1_row("Sample from 1970, no debt-service ratio", AMEND, _read("h1_long_lp", **h), _read("h1_long_var_irf", **h)),
            h1_row("Savings rate added", AMEND, _read("h1_saving_lp", **h), _read("h1_saving_var_irf", **h))]
    st = _read("h1_saving_state", **h).loc[1:4]
    i = st["p_difference"].idxmin()
    rows.append(dict(hypothesis="H1", check="Low versus high savings rate (exploratory)", timing=AMEND,
                     result=f"Largest gap in Q1–Q4 is at Q{i}: {_num(st.loc[i, 'difference'])} (p = {_p(st.loc[i, 'p_difference'])}, "
                            f"{_p(min(1, 4 * st.loc[i, 'p_difference']))} after correcting for four horizons)",
                     versus_main=DIFFERS if 4 * st.loc[i, "p_difference"] <= 0.05 else SAME))
    F = _read("h1_iv_first_stage")["first_stage_F"].max()
    rows.append(dict(hypothesis="H1", check="Lending standards as an instrument", timing=PRE,
                     result=f"Largest first-stage F is {F:.2f}, against a usual minimum of 10",
                     versus_main="Not informative" if F < 10 else "See h1_iv.csv"))
    pl = _read("h1_placebo", index_col=0).loc["(b) all of the above jointly", "p"]
    rows.append(dict(hypothesis="H1", check="Placebo: earlier data predict the shock", timing=AMEND,
                     result=f"Joint p = {_p(pl)}", versus_main="Passes" if pl > 0.05 else "Fails: shock is confounded"))
    return rows


def earlier_h2() -> list[dict]:
    names = {"level, trim 0.10": "10% trimming", "level, trim 0.20": "20% trimming",
             "detrended, burn-in 8": "Detrended burden, burn-in 8", "detrended, burn-in 16": "Detrended burden, burn-in 16"}
    main = _read("h2_threshold").set_index(["outcome", "check"])
    rows = []
    for o in h2.OUTCOMES:
        rows.append(h2_row(o, "Detrended burden", PRE, main.loc[(o, "detrended")]))
        rows.append(h2_row(o, "Without 2007Q4–2012Q4", PRE, main.loc[(o, "without_crisis")]))
        s = _read(f"h2_threshold_sensitivity_{o}", index_col="check")
        rows += [h2_row(o, label, AMEND if "burn-in" in k else PRE, s.loc[k]) for k, label in names.items()]
    return rows


def earlier_h2b() -> list[dict]:
    rows = []
    for k, label in {"level": "National data, debt-service ratio", "detrended": "National data, detrended ratio"}.items():
        for o in h2.OUTCOMES:
            r = _read(f"h2b_national_{o}_{k}", index_col="h").loc[4]
            holds = r["p_interaction"] <= 0.05 and np.sign(r["interaction"]) == h2.EXPECTED_SIGN[o]
            against = f"{DIFFERS}: does not hold" if o == "delinquency" else SAME
            rows.append(dict(hypothesis=f"H2b, {o}", check=label, timing=PRE,
                             result=f"Interaction at Q4 {_num(r['interaction'], 3)} ({_peq(r['p_interaction'])})",
                             versus_main=(SAME if o == "delinquency" else f"{DIFFERS}: expected sign") if holds else against))
    ph = _read("h2b_posthoc", index_col="check").drop(index="main result")
    for name, r in ph.iterrows():
        ok = r["interaction"] > 0 and r["p"] <= 0.025
        name = name.replace("... and credit x house price growth", "House price growth and its interaction with credit")
        rows.append(dict(hypothesis="H2b, delinquency", check=name[0].upper() + name[1:].replace("2007-2012", "2007–2012"),
                         timing=POST, result=f"Interaction {_num(r['interaction'], 3)} ({_peq(r['p'])})",
                         versus_main=SAME if ok else f"{DIFFERS}: does not hold"))
    return rows


def earlier_h3() -> list[dict]:
    label = {"age_cc_18_29": "18–29", "age_cc_30_39": "30–39", "age_cc_40_49": "40–49", "age_cc_50_59": "50–59",
             "age_cc_60_69": "60–69", "age_cc_70plus": "70+", "inc_q1": "income Q1", "inc_q2": "income Q2",
             "inc_q3": "income Q3", "inc_q4": "income Q4"}
    main = _read("h3_lead_tests_differences", index_col="group")
    lev = _read("h3_lead_tests_levels", index_col="group")
    hits, main_hits = (d.index[d["lead_p_holm"] <= 0.05] for d in (lev, main))
    kept = [g for g in main_hits if g in hits and np.sign(lev.loc[g, "sum_lead_coefs"]) == np.sign(main.loc[g, "sum_lead_coefs"])]
    beyond = any(_read(f"h3_parallel_{f}_levels")["passes"].iloc[1:].any() for f in ("age", "income"))
    signs = ", ".join(f"{label[g]} ({'+' if lev.loc[g, 'sum_lead_coefs'] > 0 else '−'})" for g in hits) or "none"
    rows = [dict(hypothesis="H3", check="Levels instead of first differences", timing=PRE,
                 result=f"Leading groups: {signs}. {'A' if beyond else 'No'} second common pattern",
                 versus_main=f"{len(kept)} of {len(main_hits)} main leads kept with the same sign")]
    loans = _read("h3_loan_types_differences", index_col="group")
    rows.append(dict(hypothesis="H3", check="Loan types instead of borrower groups", timing=PRE,
                     result=f"No type leads (smallest p = {_p(loans['lead_p'].min())})" if loans["lead_p"].min() > 0.05
                     else f"Leads found: {', '.join(loans.index[loans['lead_p'] <= 0.05])}",
                     versus_main=SAME if loans["lead_p"].min() > 0.05 else DIFFERS))
    pts, logs = (_read(f, index_col="contrast") for f in ("h3b_stress_beta", "h3b_stress_beta_logs_posthoc"))
    for d, unit, timing in ((logs, "percent", POST), (pts, "points", AMEND)):
        for i, who in enumerate(("Lowest vs highest income", "Ages 18–29 vs 60–69")):
            if unit == "points" and i == 0:
                continue        # the main H3b result, not a check
            r = d.iloc[i]
            ok = r["difference"] > 0 and r["p_difference"] <= 0.05
            rows.append(dict(hypothesis="H3b", check=f"{who}, in {unit}", timing=timing,
                             result=f"{_num(r['beta_high'])} vs {_num(r['beta_low'])}, difference {_num(r['difference'])} "
                                    f"({_peq(r['p_difference'])})",
                             versus_main=SAME if ok else f"{DIFFERS}: no significant gap"))
    return rows


# ---- The table -----------------------------------------------------------------------------------
def split_row(st: pd.DataFrame) -> dict:
    use = st.loc[SPLIT_HORIZONS]
    sig = use[use["p_difference"] <= spec()["inference"]["alpha"]]
    i = use["p_difference"].idxmin()
    return dict(hypothesis="H1", check="Shocks before versus from 2015", timing=PRE,
                result=f"Smallest p for a difference (Q1–Q4, Q20) is {_p(use.loc[i, 'p_difference'])}, at Q{i} "
                       f"({_num(use.loc[i, 'response_state0'])} before, {_num(use.loc[i, 'response_state1'])} after)",
                versus_main=DIFFERS if len(sig) else SAME)


def build(h1_res: pd.DataFrame, split: pd.DataFrame, h2_res: pd.DataFrame) -> pd.DataFrame:
    rows = []
    fits = {k: g.droplevel(["check", "model"]).dropna(axis=1, how="all")
            for k, g in h1_res.groupby(level=["check", "model"], sort=False)}
    rows += [h1_row(name, PRE, fits[(name, "LP")], fits[(name, "VAR")]) for name, m in fits if m == "LP"]
    rows += [split_row(split)] + earlier_h1()
    old = earlier_h2()
    for o in h2.OUTCOMES:
        rows += [r for r in old if r["hypothesis"] == f"H2, {o}"]
        rows += [h2_row(o, c, PRE, r) for c, r in h2_res.loc[o].iterrows()]
    return pd.DataFrame(rows + earlier_h2b() + earlier_h3())


def to_markdown(t: pd.DataFrame) -> str:
    head = ["Hypothesis", "Check", "When it was set", "Result", "Versus the main result"]
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join(["---"] * len(head)) + " |"]
    for r in t.itertuples(index=False):
        v = r.versus_main if r.versus_main in (SAME, "Passes") else f"**{r.versus_main}**"
        lines.append(f"| {r.hypothesis} | {r.check} | {r.timing} | {r.result} | {v} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    panel = load_panel()
    out = PATHS["tables"]
    out.mkdir(parents=True, exist_ok=True)
    # One job per check; seeds are fixed inside each estimate, so running in parallel changes nothing.
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs1 = [pool.submit(run_h1, panel, None, name) for name in h1_cases(panel)]
        jobs2 = [pool.submit(run_h2, panel, o, None, name) for o in h2.OUTCOMES for name in [*h2_cases(panel, o), MEDIAN]]
        h1_res, h2_res = (pd.concat([j.result() for j in jobs]) for jobs in (jobs1, jobs2))
    split = split_2015(panel)
    h1_res.to_csv(out / "robustness_h1.csv")
    split.to_csv(out / "robustness_h1_split2015.csv")
    h2_res.to_csv(out / "robustness_h2.csv")
    table = build(h1_res, split, h2_res)
    table.to_csv(out / "robustness.csv", index=False)
    (out / "robustness.md").write_text(to_markdown(table))
    print(to_markdown(table))
    print(table.groupby("hypothesis")["versus_main"].value_counts().to_string())
    print(f"\nWritten: {out}/robustness.csv, robustness.md and the new estimates in robustness_h1*.csv, robustness_h2.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
