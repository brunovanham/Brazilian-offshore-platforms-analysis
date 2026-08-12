"""Loading and cleaning of the Brazilian offshore platform dataset.

The raw file is an open dataset published in Portuguese, with bracketed column
names, decimal commas in the coordinate fields and empty strings where a
production capacity is not reported.

Nothing in this module invents source data.  Values that are missing in the raw
file stay missing after cleaning; the only values that are removed are the ones
that cannot be physically true (a water depth of zero for a floating unit, a
coordinate outside Brazil, a start-up year in the future).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# Repository layout, resolved from this file so the modules work from anywhere.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "dados-abertos-plataformas-operacao.csv"
PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "offshore_platforms_clean.csv"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"
MAPS_DIR = PROJECT_ROOT / "outputs" / "maps"
TABLES_DIR = PROJECT_ROOT / "outputs" / "tables"

# Raw header (bracketed, Portuguese) -> analysis column name.
COLUMN_MAP = {
    "[SIGLA DA INSTALAÇÃO]": "installation_code",
    "[NOME DA INSTALAÇÃO]": "installation",
    "[CAMPOS]": "field",
    "[BACIA]": "basin",
    "[OPERADOR]": "operator",
    "[CLASSIFICAÇÃO]": "classification",
    "[LÂMINA D'ÁGUA (m)]": "water_depth_m",
    "[SISTEMA DE ESCOAMENTO]": "flow_system",
    "[ANO DE INÍCIO DE OPERAÇÃO]": "startup_year",
    "[LATITUDE]": "latitude",
    "[LONGITUDE]": "longitude",
    "[CAPACIDADE DE PRODUÇÃO DE PETRÓLEO (bbl/d)]": "oil_capacity_bpd",
    "[CAPACIDADE DE PRODUÇÃO DE GÁS NATURAL (Mil m³/d)]": "gas_capacity_km3d",
}

# Long official classification -> short label used in charts and groupings.
PLATFORM_TYPE_MAP = {
    "Floating Production Storage Offloading - FPSO": "FPSO",
    "Semissubmersível - SS": "Semi-submersible",
    "Plataforma Fixa - Jaqueta": "Fixed (Jacket)",
    "Plataforma Fixa - Caisson": "Fixed (Caisson)",
    "Tension Leg Platform - TLP": "TLP",
}

# Portuguese flow system -> English label.
FLOW_SYSTEM_MAP = {
    "Navio Aliviador": "Shuttle tanker",
    "Duto": "Pipeline",
    "Navio Aliviador e Duto": "Shuttle tanker and pipeline",
}

# Bounding box for Brazilian offshore acreage, used only to flag coordinates
# that cannot correspond to a platform on the Brazilian continental shelf.
LAT_BOUNDS = (-35.0, 6.0)
LON_BOUNDS = (-55.0, -25.0)

# A start-up year outside this window is treated as a data entry problem.
YEAR_BOUNDS = (1960, 2030)

NUMERIC_COLUMNS = [
    "water_depth_m",
    "startup_year",
    "latitude",
    "longitude",
    "oil_capacity_bpd",
    "gas_capacity_km3d",
]


def load_raw(path: Path | str = RAW_PATH) -> pd.DataFrame:
    """Read the raw open dataset exactly as published (all columns as text)."""
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)


def _to_number(series: pd.Series) -> pd.Series:
    """Convert a text column to float, treating the comma as a decimal separator."""
    cleaned = (
        series.astype(str)
        .str.strip()
        .str.replace(".", "", regex=False)  # thousands separator, when present
        .str.replace(",", ".", regex=False)  # decimal comma
        .replace({"": None, "nan": None, "None": None})
    )
    return pd.to_numeric(cleaned, errors="coerce")


def clean(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Return the analysis-ready table built from the raw dataset."""
    df = df_raw.rename(columns=COLUMN_MAP).copy()

    # Text columns: strip whitespace, empty string becomes missing.
    text_columns = [c for c in df.columns if c not in NUMERIC_COLUMNS]
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip().replace({"": None, "nan": None})

    for col in NUMERIC_COLUMNS:
        df[col] = _to_number(df[col])

    # Drop rows with no installation name (trailing blank lines in the source).
    df = df[df["installation"].notna()].copy()

    # Short platform type; anything unmapped keeps the original text.
    df["platform_type"] = df["classification"].map(PLATFORM_TYPE_MAP).fillna(df["classification"])

    # Coarser grouping used where five categories would be too many to colour
    # apart reliably (scatter plots, maps).  The two fixed variants differ in
    # substructure, not in the way they sit on the seabed.
    df["platform_group"] = df["platform_type"].replace(
        {"Fixed (Jacket)": "Fixed", "Fixed (Caisson)": "Fixed"}
    )
    df["flow_system_en"] = df["flow_system"].map(FLOW_SYSTEM_MAP).fillna(df["flow_system"])

    # Fixed platforms sit on the seabed; floating units do not.  The split is
    # useful in several notebooks, so it is computed once here.
    df["is_floating"] = ~df["platform_type"].str.startswith("Fixed", na=False)

    # Operator names carry legal suffixes that add nothing to a chart axis.
    df["operator_short"] = df["operator"].apply(_shorten_operator)

    # A field cell can list several fields separated by " / ".
    df["field_list"] = df["field"].apply(
        lambda v: [f.strip() for f in v.split("/")] if isinstance(v, str) else []
    )
    df["n_fields"] = df["field_list"].apply(len)

    df = _apply_validity_rules(df)

    # Platform age is a calculated metric, not source data.
    reference_year = int(np.nanmax(df["startup_year"].to_numpy(dtype=float)))
    df["platform_age_years"] = reference_year - df["startup_year"]

    ordered = [
        "installation_code",
        "installation",
        "field",
        "n_fields",
        "basin",
        "operator",
        "operator_short",
        "classification",
        "platform_type",
        "platform_group",
        "is_floating",
        "water_depth_m",
        "flow_system",
        "flow_system_en",
        "startup_year",
        "platform_age_years",
        "latitude",
        "longitude",
        "oil_capacity_bpd",
        "gas_capacity_km3d",
    ]
    return df[ordered].sort_values("installation").reset_index(drop=True)


# Casing that `str.title()` gets wrong for the operators present in this file.
OPERATOR_DISPLAY_FIXES = {
    "Bw Energy": "BW Energy",
    "Totalenergies": "TotalEnergies",
    "Prio Bravo": "PRIO Bravo",
    "Prio Forte": "PRIO Forte",
    "Prio Tigris": "PRIO Tigris",
    "3R Petroleum": "3R Petroleum",
}


def _shorten_operator(name: object) -> object:
    """Trim the legal form from an operator name, keeping it recognisable."""
    if not isinstance(name, str):
        return name
    short = name.split(" - ")[-1] if " - " in name else name
    for suffix in (
        " PETRÓLEO E GÁS DO BRASIL LTDA.",
        " PETRÓLEO & GÁS LTDA.",
        " BRASIL PETRÓLEO LTDA.",
        " BRASIL ENERGIA LTDA.",
        " DO BRASIL LTDA.",
        " MAROMBA DO BRASIL LTDA",
        " EP BRASIL LTDA.",
        " OFFSHORE S.A.",
        " ENERGIA S.A.",
        " LTDA.",
        " S.A.",
        " S.A",
    ):
        if short.endswith(suffix):
            short = short[: -len(suffix)]
            break
    short = short.strip().title()
    return OPERATOR_DISPLAY_FIXES.get(short, short)


def _apply_validity_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Blank out values that cannot be true, leaving everything else untouched.

    Only three rules are applied, and each one turns a value into a missing
    value rather than replacing it with an estimate:

    1. A water depth of zero or below is not a measurement.
    2. A start-up year outside 1960-2030 is a data entry problem.
    3. A coordinate outside the Brazilian offshore bounding box is unusable.

    Water depths that happen to look like years (1890 m, 1900 m, 1985 m) are
    kept: those installations sit in the Santos Basin pre-salt, where such
    depths are the norm.
    """
    df = df.copy()

    df.loc[df["water_depth_m"] <= 0, "water_depth_m"] = np.nan

    bad_year = (df["startup_year"] < YEAR_BOUNDS[0]) | (df["startup_year"] > YEAR_BOUNDS[1])
    df.loc[bad_year, "startup_year"] = np.nan

    bad_coord = (
        (df["latitude"] < LAT_BOUNDS[0])
        | (df["latitude"] > LAT_BOUNDS[1])
        | (df["longitude"] < LON_BOUNDS[0])
        | (df["longitude"] > LON_BOUNDS[1])
    )
    df.loc[bad_coord, ["latitude", "longitude"]] = np.nan

    # A reported capacity of exactly zero means "no capacity reported" here, not
    # "a unit that produces nothing", so it becomes missing as well.
    for col in ("oil_capacity_bpd", "gas_capacity_km3d"):
        df.loc[df[col] == 0, col] = np.nan

    return df


def data_quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Per-column missing counts, distinct values and dtype."""
    report = pd.DataFrame(
        {
            "dtype": df.dtypes.astype(str),
            "missing": df.isna().sum(),
            "missing_pct": (df.isna().mean() * 100).round(1),
            "distinct": df.nunique(dropna=True),
        }
    )
    report.index.name = "column"
    return report.reset_index()


def load_clean(path: Path | str = PROCESSED_PATH) -> pd.DataFrame:
    """Read the processed table written by notebook 01."""
    return pd.read_csv(path)


def save_clean(df: pd.DataFrame, path: Path | str = PROCESSED_PATH) -> Path:
    """Write the processed table, creating the folder if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path
