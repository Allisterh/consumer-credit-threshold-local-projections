"""Draw the descriptive and result charts: python -m src.figures

Reads data/processed/analysis_quarterly.csv. Writes each chart to outputs/figures/ and the
data behind it (the chart's table view) to outputs/tables/.
"""

from __future__ import annotations

import sys

import pandas as pd

from src.config import PATHS
from src.figures import style
from src.figures.charts import CHARTS
from src.figures.results import credit_effect_by_burden, income_gap
from src.models.h2b import load_state_panel


def load_panel() -> pd.DataFrame:
    path = PATHS["processed"] / "analysis_quarterly.csv"
    if not path.exists():
        sys.exit(f"{path} not found. Run `make clean-data` first.")
    panel = pd.read_csv(path, index_col="quarter")
    panel.index = pd.PeriodIndex(panel.index, freq="Q")
    return panel


def main() -> int:
    style.apply_style()
    panel = load_panel()
    jobs = {name: (draw, panel) for name, draw in CHARTS.items()}
    if (PATHS["processed"] / "state_panel.csv").exists():
        jobs["fig8_credit_effect_by_debt"] = (credit_effect_by_burden, load_state_panel())
    else:
        print("  fig8 skipped: run `python -m src.fetch --source states` and `python -m src.clean.states` first")
    jobs["fig9_income_gap"] = (income_gap, panel)
    for name, (draw, data) in jobs.items():
        table = draw(data, PATHS["figures"])
        PATHS["tables"].mkdir(parents=True, exist_ok=True)
        table.to_csv(PATHS["tables"] / f"{name}_data.csv")
        print(f"  {name}.png  ({len(table)} rows)")
    print(f"Figures: {PATHS['figures']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
