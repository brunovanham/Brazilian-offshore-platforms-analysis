"""Descriptive statistics and correlation helpers.

Every function here works on pairwise-complete data and reports the sample size
used, because production capacity is missing for a sizeable share of the
installations and a correlation computed on twenty units means something rather
different from one computed on seventy.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats


def describe_numeric(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Count, missing, mean, median, spread and range for the given columns."""
    rows = []
    for col in columns:
        s = pd.to_numeric(df[col], errors="coerce")
        valid = s.dropna()
        rows.append(
            {
                "variable": col,
                "n": int(valid.size),
                "missing": int(s.isna().sum()),
                "mean": valid.mean(),
                "std": valid.std(),
                "min": valid.min(),
                "q25": valid.quantile(0.25),
                "median": valid.median(),
                "q75": valid.quantile(0.75),
                "max": valid.max(),
            }
        )
    return pd.DataFrame(rows).round(2)


def correlation_pair(df: pd.DataFrame, x: str, y: str) -> dict:
    """Pearson and Spearman correlation for one pair, on complete cases only."""
    sub = df[[x, y]].apply(pd.to_numeric, errors="coerce").dropna()
    n = len(sub)
    if n < 3:
        return {"x": x, "y": y, "n": n, "pearson_r": np.nan, "pearson_p": np.nan,
                "spearman_rho": np.nan, "spearman_p": np.nan}
    pr, pp = stats.pearsonr(sub[x], sub[y])
    sr, sp = stats.spearmanr(sub[x], sub[y])
    return {
        "x": x,
        "y": y,
        "n": n,
        "pearson_r": round(float(pr), 3),
        "pearson_p": round(float(pp), 4),
        "spearman_rho": round(float(sr), 3),
        "spearman_p": round(float(sp), 4),
    }


def correlation_table(df: pd.DataFrame, columns: list[str], pairs=None) -> pd.DataFrame:
    """Correlation results for every pair (or a given list of pairs)."""
    pairs = list(pairs) if pairs is not None else list(combinations(columns, 2))
    return pd.DataFrame([correlation_pair(df, x, y) for x, y in pairs])


def group_summary(df: pd.DataFrame, by: str, min_count: int = 1) -> pd.DataFrame:
    """Standard per-group profile used for basins, operators and clusters."""
    grouped = df.groupby(by, dropna=True)
    out = pd.DataFrame(
        {
            "installations": grouped.size(),
            "median_depth_m": grouped["water_depth_m"].median(),
            "mean_depth_m": grouped["water_depth_m"].mean(),
            "max_depth_m": grouped["water_depth_m"].max(),
            "median_startup_year": grouped["startup_year"].median(),
            "units_with_oil_capacity": grouped["oil_capacity_bpd"].count(),
            "total_oil_capacity_bpd": grouped["oil_capacity_bpd"].sum(min_count=1),
            "median_oil_capacity_bpd": grouped["oil_capacity_bpd"].median(),
            "units_with_gas_capacity": grouped["gas_capacity_km3d"].count(),
            "total_gas_capacity_km3d": grouped["gas_capacity_km3d"].sum(min_count=1),
            "median_gas_capacity_km3d": grouped["gas_capacity_km3d"].median(),
        }
    )
    out = out[out["installations"] >= min_count]
    return out.sort_values("installations", ascending=False).round(1)


def compare_two_groups(df: pd.DataFrame, by: str, a: str, b: str, value: str) -> dict:
    """Compare one numeric variable between two groups.

    Reports medians and a Mann-Whitney U test, which does not assume normality
    and is a reasonable choice for the small, skewed samples in this dataset.
    """
    sa = pd.to_numeric(df.loc[df[by] == a, value], errors="coerce").dropna()
    sb = pd.to_numeric(df.loc[df[by] == b, value], errors="coerce").dropna()
    result = {
        "variable": value,
        "group_a": a,
        "n_a": int(sa.size),
        "median_a": round(float(sa.median()), 1) if sa.size else np.nan,
        "group_b": b,
        "n_b": int(sb.size),
        "median_b": round(float(sb.median()), 1) if sb.size else np.nan,
    }
    if sa.size >= 3 and sb.size >= 3:
        u, p = stats.mannwhitneyu(sa, sb, alternative="two-sided")
        result["mannwhitney_u"] = float(u)
        result["p_value"] = round(float(p), 4)
    else:
        result["mannwhitney_u"] = np.nan
        result["p_value"] = np.nan
    return result


def concentration(values: pd.Series) -> dict:
    """Share held by the largest holder and by the top three, plus HHI.

    HHI is the Herfindahl-Hirschman Index on shares expressed in percent, the
    usual 0-10000 scale.
    """
    v = pd.to_numeric(values, errors="coerce").dropna()
    v = v[v > 0]
    total = v.sum()
    if total <= 0:
        return {"top1_share_pct": np.nan, "top3_share_pct": np.nan, "hhi": np.nan}
    shares = (v / total * 100).sort_values(ascending=False)
    return {
        "top1_share_pct": round(float(shares.iloc[0]), 1),
        "top3_share_pct": round(float(shares.head(3).sum()), 1),
        "hhi": round(float((shares**2).sum()), 0),
    }
