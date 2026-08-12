"""Exploratory indices built for this analysis.

These are not oil and gas industry metrics.  They exist to make relative
comparison between the installations in this dataset easier, and they only have
meaning inside it: every score is a position relative to the other units in the
same file, so adding or removing platforms changes the scores.

Two indices are defined:

* Production Scale Index (PSI) - relative installed production capacity.
* Offshore Intensity Index (OII) - water depth combined with production scale.

Both are built on percentile ranks rather than raw values, so a single very
large unit cannot dominate the scale, and both refuse to guess: a unit missing
one of the required inputs gets a missing score, never an imputed one.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Default OII weights: depth carries half because it is the physical
# characteristic of the operating environment; the two capacity terms split the
# rest.  Section 9 of the README tests how much this choice matters.
DEFAULT_OII_WEIGHTS = {"depth": 0.50, "oil": 0.25, "gas": 0.25}

SCENARIOS = {
    "A (50/25/25)": {"depth": 0.50, "oil": 0.25, "gas": 0.25},
    "B (40/30/30)": {"depth": 0.40, "oil": 0.30, "gas": 0.30},
    "C (60/20/20)": {"depth": 0.60, "oil": 0.20, "gas": 0.20},
}


def percentile_rank(series: pd.Series) -> pd.Series:
    """Percentile rank on a 0-100 scale, ignoring missing values.

    Ties share the average rank; units with a missing input keep a missing
    percentile so they are excluded downstream rather than scored as zero.
    """
    s = pd.to_numeric(series, errors="coerce")
    return s.rank(pct=True, na_option="keep") * 100


def production_scale_index(df: pd.DataFrame) -> pd.Series:
    """PSI = mean of the oil and gas capacity percentiles.

    Only computed where both capacities are reported: averaging one available
    percentile with a missing one would silently treat "not reported" as a
    value.
    """
    oil_p = percentile_rank(df["oil_capacity_bpd"])
    gas_p = percentile_rank(df["gas_capacity_km3d"])
    psi = (oil_p + gas_p) / 2
    return psi.where(oil_p.notna() & gas_p.notna()).round(1)


def offshore_intensity_index(df: pd.DataFrame, weights: dict | None = None) -> pd.Series:
    """OII = weighted mean of the depth, oil capacity and gas capacity percentiles."""
    w = dict(DEFAULT_OII_WEIGHTS if weights is None else weights)
    total = sum(w.values())
    if not np.isclose(total, 1.0):
        raise ValueError(f"weights must sum to 1, got {total}")

    depth_p = percentile_rank(df["water_depth_m"])
    oil_p = percentile_rank(df["oil_capacity_bpd"])
    gas_p = percentile_rank(df["gas_capacity_km3d"])

    oii = w["depth"] * depth_p + w["oil"] * oil_p + w["gas"] * gas_p
    complete = depth_p.notna() & oil_p.notna() & gas_p.notna()
    return oii.where(complete).round(1)


def add_indices(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of the table with the percentile inputs and both indices."""
    out = df.copy()
    out["depth_percentile"] = percentile_rank(out["water_depth_m"]).round(1)
    out["oil_percentile"] = percentile_rank(out["oil_capacity_bpd"]).round(1)
    out["gas_percentile"] = percentile_rank(out["gas_capacity_km3d"]).round(1)
    out["production_scale_index"] = production_scale_index(out)
    out["offshore_intensity_index"] = offshore_intensity_index(out)
    return out


def sensitivity_table(df: pd.DataFrame, scenarios: dict | None = None) -> pd.DataFrame:
    """OII score and rank for each installation under each weighting scenario."""
    scenarios = SCENARIOS if scenarios is None else scenarios
    out = df[["installation", "basin", "platform_type"]].copy()
    for name, weights in scenarios.items():
        score = offshore_intensity_index(df, weights)
        out[f"score_{name}"] = score
        out[f"rank_{name}"] = score.rank(ascending=False, method="min")
    scored = out.dropna(subset=[c for c in out.columns if c.startswith("score_")])
    first_rank = [c for c in scored.columns if c.startswith("rank_")][0]
    return scored.sort_values(first_rank).reset_index(drop=True)


def rank_stability(sens: pd.DataFrame) -> pd.DataFrame:
    """How far each unit's rank moves across the scenarios.

    A metric whose ranking survives a change in the weights is easier to trust;
    one that reshuffles is telling you the weights, not the data, are driving
    the result.
    """
    rank_cols = [c for c in sens.columns if c.startswith("rank_")]
    out = sens[["installation"]].copy()
    out["best_rank"] = sens[rank_cols].min(axis=1)
    out["worst_rank"] = sens[rank_cols].max(axis=1)
    out["rank_range"] = out["worst_rank"] - out["best_rank"]
    return out.sort_values("rank_range", ascending=False).reset_index(drop=True)
