"""The two headline result charts (step 21). Each returns the plotted data as a table.

fig8 redraws the H2b state-panel estimates; fig9 shows the income gap behind H3b. Neither adds a test.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from src.figures import style as s
from src.models import panel as pm

PER = 10    # effects are shown per 10% credit growth


# 8 ---------------------------------------------------------------------------------------
def credit_effect_by_burden(states: pd.DataFrame, out: Path) -> pd.DataFrame:
    """Credit growth's association with the change in delinquency at each level of debt-to-income."""
    from src.models.h2b import EQUATIONS
    y, controls = EQUATIONS["delinquency"]
    i = pm.interaction(states, y, "credit_growth", "burden_L1", controls)
    t = pm.threshold(states, y, "credit_growth", "burden_L1", controls, reps=0)      # the test itself is in h2b.py
    burden = pm.prepare(states, y, "credit_growth", "burden_L1", controls)["burden_L1"]

    lo, hi = burden.quantile([0.01, 0.99])
    x = np.linspace(lo, hi, 120)
    d = x - i["burden_mean"]
    line = i["coef_credit_growth"] + i["coef_g_x_q"] * d
    se = np.sqrt(i["se_credit_growth"] ** 2 + d ** 2 * i["se_g_x_q"] ** 2 + 2 * d * i["cov_g_g_x_q"])
    crit = stats.t.ppf(0.975, i["states"] - 1)
    table = pd.DataFrame({"effect": line, "lo95": line - crit * se, "hi95": line + crit * se}, index=x) * PER
    cut = t["threshold"]
    table["threshold_model"] = np.where(x <= cut, t["coef_low"], t["coef_high"]) * PER

    fig = plt.figure(figsize=(9, 6.6))
    ax = fig.add_axes([0.065, 0.31, 0.90, 0.42])
    dist = fig.add_axes([0.065, 0.14, 0.90, 0.10], sharex=ax)
    band = ax.fill_between(x, table["lo95"], table["hi95"], color=s.BLUE, alpha=0.12, lw=0, label="95% band")
    (grad,) = ax.plot(x, table["effect"], color=s.BLUE, lw=s.LINE_W, zorder=3, label="Effect rising steadily with debt")
    for a, b, v in [(lo, cut, t["coef_low"]), (cut, hi, t["coef_high"])]:
        (step,) = ax.plot([a, b], [v * PER] * 2, color=s.ORANGE, lw=2.4, zorder=4, solid_capstyle="butt",
                          label=f"Effect changing once, at {cut:.2f}")
    ax.text(lo, t["coef_low"] * PER + 0.025, f"{t['coef_low'] * PER:.2f} points", fontsize=9.5, color=s.INK["primary"])
    ax.text(hi, t["coef_high"] * PER - 0.025, f"{t['coef_high'] * PER:.2f} points", fontsize=9.5, ha="right", va="top",
            color=s.INK["primary"])
    ax.axhline(0, color=s.AXIS, lw=1.0, zorder=1)
    ax.tick_params(length=0, labelbottom=False)
    ax.set_xlim(lo - 0.02, hi + 0.02)
    ax.set_title("Change in delinquency that goes with 10% credit growth, same year (percentage points)", loc="left", fontsize=10,
                 color=s.INK["secondary"], pad=26)
    ax.legend(handles=[grad, band, step], loc="lower left", bbox_to_anchor=(-0.008, 0.995), ncol=3,
              handlelength=1.6, columnspacing=1.6)
    dist.hist(burden[burden.between(lo, hi)], bins=36, color=s.GRAY, edgecolor=s.SURFACE, linewidth=1.0)
    dist.set_title("Number of state-years at each level", loc="left", fontsize=9, color=s.INK["secondary"], pad=3)
    dist.set_xlabel("Household debt relative to income, previous year (excludes student loans)", fontsize=9.5)
    dist.tick_params(axis="y", length=0)
    dist.locator_params(axis="y", nbins=2)
    s.header(fig, "The same credit growth goes with more delinquency where debt is higher",
             f"50 states and D.C., {i['years'].replace('-', '–')}, compared within the same year. The two lines are two ways of "
             "estimating one pattern. This is an association, not a causal effect.",
             "Source: New York Fed Consumer Credit Panel/Equifax; BEA via FRED. Middle 98% of debt levels shown.")
    s.save(fig, out / "fig8_credit_effect_by_debt.png")
    return table.round(4).rename_axis("debt_to_income")


# 9 ---------------------------------------------------------------------------------------
def income_gap(panel: pd.DataFrame, out: Path) -> pd.DataFrame:
    """Lowest- versus highest-income zip codes: the gap in points and the ratio."""
    data = panel[["inc_q1", "inc_q4", "pandemic"]].dropna(subset=["inc_q1", "inc_q4"]).copy()
    data["gap_points"] = data["inc_q1"] - data["inc_q4"]
    data["ratio"] = data["inc_q1"] / data["inc_q4"]
    x = s.decimal_year(data.index)
    low, high = s.RAMP4_DARK_FIRST[0], s.RAMP4_DARK_FIRST[3]      # the same colors as in fig6

    fig = plt.figure(figsize=(9, 6.6))
    top = fig.add_axes([0.065, 0.40, 0.80, 0.375])
    bot = fig.add_axes([0.065, 0.09, 0.80, 0.21], sharex=top)
    (a,) = top.plot(x, data["inc_q1"], color=low, lw=s.LINE_W, zorder=3, label="Lowest-income quarter of zip codes")
    (b,) = top.plot(x, data["inc_q4"], color=high, lw=s.LINE_W, zorder=3, label="Highest-income quarter")
    s.end_dot(top, x[-1], data["inc_q1"].iloc[-1], low)
    s.end_dot(top, x[-1], data["inc_q4"].iloc[-1], high)
    for q in (data["gap_points"].idxmin(), data["gap_points"].idxmax()):
        k = data.index.get_loc(q)
        top.plot([x[k]] * 2, [data["inc_q4"].iloc[k], data["inc_q1"].iloc[k]], color=s.INK["muted"], lw=1.0, zorder=2)
        top.text(x[k] + 0.1, (data["inc_q4"].iloc[k] + data["inc_q1"].iloc[k]) / 2,
                 f"{data['gap_points'].iloc[k]:.1f} points", fontsize=9.5, va="center", color=s.INK["primary"])
    top.set_ylim(0, None)
    s.percent_axis(top)
    shade = s.shade_pandemic(top, data)
    top.legend(handles=[a, b] + ([shade] if shade else []), loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncol=3,
               handlelength=1.6, columnspacing=1.6)
    s.end_labels(top, [("Lowest", x[-1], data["inc_q1"].iloc[-1]), ("Highest", x[-1], data["inc_q4"].iloc[-1])], dx=0.3)

    bot.plot(x, data["ratio"], color=s.ORANGE, lw=s.LINE_W, zorder=3)
    s.end_dot(bot, x[-1], data["ratio"].iloc[-1], s.ORANGE)
    s.shade_pandemic(bot, data)
    bot.set_ylim(0, max(3.2, data["ratio"].max() * 1.1))
    bot.set_title("Lowest-income rate as a multiple of the highest-income rate", loc="left", fontsize=10,
                  color=s.INK["secondary"], pad=6)
    bot.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}x")
    bot.set_yticks([0, 1, 2, 3])
    s.end_labels(bot, [(f"{data['ratio'].iloc[-1]:.1f}x", x[-1], data["ratio"].iloc[-1])], dx=0.3)
    bot.tick_params(axis="y", length=0)
    top.tick_params(axis="x", labelbottom=False, length=0)
    s.year_ticks(bot, 2016, 2026, 2)
    top.set_xlim(x[0] - 0.2, x[-1] + 0.4)
    s.header(fig, "The income gap in card delinquency widens in points more than in proportion",
             "Share of card balances moving into serious delinquency (90+ days late), four-quarter sum, by zip-code income. "
             f"Only {len(data)} quarters.",
             f"Source: New York Fed Consumer Credit Panel/Equifax. Data through {data.index.max()}.")
    s.save(fig, out / "fig9_income_gap.png")
    return data[["inc_q1", "inc_q4", "gap_points", "ratio"]].round(3).rename_axis("quarter")
