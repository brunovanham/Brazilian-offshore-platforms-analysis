"""Shared plotting style and chart helpers.

Every figure in the project goes through this module so the charts read as one
system: the same palette, the same recessive grid, the same mark weights.

Colour policy
-------------
`CATEGORICAL` is the fixed slot order for charts where only neighbouring marks
have to be told apart (bars, stacked segments, lines).  `CATEGORICAL_ALLPAIRS`
is the shorter, four-slot list used where any two marks can end up side by side
(scatter plots, maps), because a longer list cannot be kept distinguishable
under colour-vision deficiency in that situation.  Hues are assigned in a fixed
order and never cycled, and colour never encodes rank.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

FIGURES_DIR = Path(__file__).resolve().parents[1] / "outputs" / "figures"

SURFACE = "#fcfcfb"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
TEXT_MUTED = "#7c7b76"
GRID = "#e5e4e0"

# Fixed slot order, used for bars/lines/stacks (neighbouring marks only).
CATEGORICAL = [
    "#2a78d6",  # blue
    "#eb6834",  # orange
    "#1baf7a",  # aqua
    "#eda100",  # yellow
    "#e87ba4",  # magenta
    "#008300",  # green
    "#4a3aa7",  # violet
    "#e34948",  # red
]

# Four slots that stay distinguishable when *any* pair can appear together.
CATEGORICAL_ALLPAIRS = ["#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"]

# Single-hue ramp for magnitude (light to dark).
SEQUENTIAL = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

# Stable colour per platform group, so a chart that filters to a subset does not
# repaint the survivors.
PLATFORM_GROUP_COLORS = {
    "FPSO": CATEGORICAL_ALLPAIRS[0],
    "Fixed": CATEGORICAL_ALLPAIRS[1],
    "Semi-submersible": CATEGORICAL_ALLPAIRS[2],
    "TLP": CATEGORICAL_ALLPAIRS[3],
}

PLATFORM_GROUP_MARKERS = {"FPSO": "o", "Fixed": "s", "Semi-submersible": "^", "TLP": "D"}


def set_style() -> None:
    """Apply the project matplotlib style. Call once at the top of a notebook."""
    mpl.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "savefig.dpi": 160,
            "savefig.bbox": "tight",
            "figure.figsize": (9, 5.2),
            "font.size": 10.5,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 12,
            "axes.labelsize": 10.5,
            "axes.labelcolor": TEXT_SECONDARY,
            "axes.edgecolor": GRID,
            "axes.linewidth": 1.0,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID,
            "grid.linewidth": 1.0,
            "text.color": TEXT_PRIMARY,
            "xtick.color": TEXT_SECONDARY,
            "ytick.color": TEXT_SECONDARY,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.frameon": False,
            "legend.fontsize": 9.5,
            "lines.linewidth": 2.0,
            "lines.markersize": 8,
            "axes.prop_cycle": mpl.cycler(color=CATEGORICAL),
        }
    )


def save_figure(fig, name: str, directory: Path | str = FIGURES_DIR) -> Path:
    """Write a figure to outputs/figures and return the path."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (name if name.endswith(".png") else f"{name}.png")
    fig.savefig(path)
    return path


def barh(
    labels,
    values,
    title: str,
    xlabel: str = "",
    color: str = CATEGORICAL[0],
    value_fmt: str = "{:,.0f}",
    ax=None,
):
    """Horizontal bar chart with rounded data ends and direct value labels.

    Horizontal bars are the default for ranked categories: the labels stay
    readable without rotation however long the operator or platform name is.
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 0.42 * len(labels) + 1.8))
    y = range(len(labels))
    ax.barh(y, values, color=color, height=0.62, zorder=3)
    ax.set_yticks(list(y), labels)
    ax.invert_yaxis()
    ax.grid(axis="x", zorder=0)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    span = max(values) if len(values) else 1
    for yi, v in zip(y, values):
        ax.text(v + span * 0.012, yi, value_fmt.format(v), va="center", fontsize=9, color=TEXT_SECONDARY)
    ax.set_xlim(0, span * 1.16)
    ax.spines["left"].set_color(GRID)
    return ax


def scatter_by_group(
    df: pd.DataFrame,
    x: str,
    y: str,
    group: str = "platform_group",
    size: str | None = None,
    title: str = "",
    xlabel: str = "",
    ylabel: str = "",
    size_scale: float = 1.0,
    ax=None,
):
    """Scatter plot coloured *and* shaped by group, so identity is never colour-alone."""
    if ax is None:
        _, ax = plt.subplots()
    # Units with no value for the size variable are drawn at the floor size,
    # taken from the whole table so a group that is entirely missing still shows.
    size_floor = df[size].min() if size is not None else None
    for name, chunk in df.groupby(group):
        color = PLATFORM_GROUP_COLORS.get(name, CATEGORICAL_ALLPAIRS[0])
        marker = PLATFORM_GROUP_MARKERS.get(name, "o")
        sizes = 70.0
        if size is not None:
            sizes = 30 + chunk[size].fillna(size_floor) * size_scale
        ax.scatter(
            chunk[x],
            chunk[y],
            s=sizes,
            c=color,
            marker=marker,
            alpha=0.85,
            linewidths=1.4,
            edgecolors=SURFACE,
            label=name,
            zorder=3,
        )
    ax.set_axisbelow(True)
    ax.set_title(title)
    ax.set_xlabel(xlabel or x)
    ax.set_ylabel(ylabel or y)
    ax.legend(loc="best")
    return ax


def annotate_note(ax, text: str) -> None:
    """Add a small caption under the axes, for units, sample size or caveats."""
    ax.annotate(
        text,
        xy=(0, -0.16),
        xycoords="axes fraction",
        fontsize=8.5,
        color=TEXT_MUTED,
        va="top",
    )
