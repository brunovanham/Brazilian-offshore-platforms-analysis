"""Instagram cards (1080x1350) built from the processed dataset.

The numbers on the cards come from the same processed file the notebooks read,
so a card can never drift away from the analysis behind it.  Every card is
produced in two languages: Portuguese for a Brazilian audience and English to
match the study itself.  All wording lives in `TEXT`, so a card is never
translated by editing plotting code.

Run from the repository root:

    python src/social_cards.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import visualization as viz

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "offshore_platforms_clean.csv"
SOCIAL_DIR = ROOT / "outputs" / "social"

# 1080 x 1350 px at dpi 160 — the 4:5 portrait frame Instagram shows largest.
CARD_SIZE = (6.75, 8.4375)
CARD_DPI = 160

LANGUAGES = ("pt", "en")

TEXT = {
    "pt": {
        "dir": "pt",
        "handle": "Bruno van Ham Colchete  ·  dados abertos da ANP",
        "thousands": ".",
        "platform_labels": {
            "FPSO": "FPSO",
            "Fixed": "Fixa",
            "Semi-submersible": "Semissubmersível",
            "TLP": "TLP",
        },
        "card1": {
            "file": "ig_01_profundidade_por_ano",
            "title": "Para onde foi\no offshore brasileiro",
            "subtitle": "79 plataformas em operação, pelo ano em que entraram\nem operação e pela lâmina d'água em que estão.",
            "xlabel": "Ano de entrada em operação",
            "ylabel": "Lâmina d'água (m)",
            "note": "Cada ponto é uma instalação. O eixo vertical está invertido:\nquanto mais baixo o ponto, mais fundo a plataforma opera.",
        },
        "card2": {
            "file": "ig_02_mediana_por_coorte",
            "title": "De 120 m para\ncerca de 2.000 m",
            "subtitle": "Mediana da lâmina d'água das unidades que entraram\nem operação em cada janela de cinco anos.",
            "xlabel": "Coorte de entrada em operação",
            "ylabel": "Lâmina d'água mediana (m)",
            "note": "A mudança tem cara de degrau, não de rampa: até o fim\ndos anos 1990 quase tudo operava abaixo de 300 m.",
        },
        "card3": {
            "file": "ig_03_o_que_nao_confirmou",
            "title": "Três coisas que os dados\nnão confirmaram",
            "subtitle": "Achados que contrariam o que eu esperava encontrar.",
            "note": "Cada afirmação sai de um notebook do repositório, com a tabela\nque a sustenta salva em outputs/tables.",
            "items": [
                (
                    "Santos produz mais que Campos?",
                    "Santos é mais funda (2.070 m contra 670 m) e mais nova,\ncom diferença clara. Já a vantagem em capacidade de óleo\nnão é estatisticamente significativa (p = 0,14).",
                ),
                (
                    "Mais fundo significa maior capacidade?",
                    "Só até certo ponto. A relação existe, mas achata acima de\n1.500 m: uma reta explica 32% da variação. As unidades\nmais profundas não são as maiores.",
                ),
                (
                    "Plataformas formam grupos naturais?",
                    "Não de forma limpa. O K-Means encontrou um gradiente, e\num dos “grupos” é uma única plataforma de gás.",
                ),
            ],
        },
    },
    "en": {
        "dir": "en",
        "handle": "Bruno van Ham Colchete  ·  ANP open data",
        "thousands": ",",
        "platform_labels": {
            "FPSO": "FPSO",
            "Fixed": "Fixed",
            "Semi-submersible": "Semi-submersible",
            "TLP": "TLP",
        },
        "card1": {
            "file": "ig_01_depth_by_startup_year",
            "title": "Where Brazil's\noffshore fleet went",
            "subtitle": "79 operating platforms, by the year they started up\nand the water depth they work in.",
            "xlabel": "Start-up year",
            "ylabel": "Water depth (m)",
            "note": "Each point is one installation. The vertical axis is inverted:\nthe lower the point, the deeper the platform operates.",
        },
        "card2": {
            "file": "ig_02_median_depth_by_cohort",
            "title": "From 120 m to\naround 2,000 m",
            "subtitle": "Median water depth of the units that entered operation\nin each five-year window.",
            "xlabel": "Start-up cohort",
            "ylabel": "Median water depth (m)",
            "note": "The shape is a step rather than a slope: until the late 1990s\nalmost everything operated below 300 m.",
        },
        "card3": {
            "file": "ig_03_what_did_not_hold",
            "title": "Three things the data\ndid not confirm",
            "subtitle": "Results that went against what I expected to find.",
            "note": "Every statement comes from a notebook in the repository, with the\ntable behind it saved in outputs/tables.",
            "items": [
                (
                    "Does Santos out-produce Campos?",
                    "Santos is deeper (2,070 m against 670 m) and newer, both\nclearly so. Its oil capacity advantage, though, is not\nstatistically significant (p = 0.14).",
                ),
                (
                    "Does deeper mean higher capacity?",
                    "Only up to a point. The relationship exists but flattens\nabove 1,500 m: a straight line explains 32% of the variation.\nThe deepest units are not the largest.",
                ),
                (
                    "Do platforms form natural groups?",
                    "Not cleanly. K-Means found a gradient, and one of the\n“clusters” is a single gas platform.",
                ),
            ],
        },
    },
}


def _card():
    """A blank card with the project surface and no automatic tight cropping."""
    fig = plt.figure(figsize=CARD_SIZE, dpi=CARD_DPI)
    fig.patch.set_facecolor(viz.SURFACE)
    return fig


def _headline(fig, title: str, subtitle: str, size: float = 26) -> None:
    """Title and subtitle at the top of the card.

    The subtitle is placed from the number of title lines rather than at a fixed
    height, so a two-line title never lands on top of it.
    """
    fig.text(0.085, 0.955, title, fontsize=size, fontweight="bold", color=viz.TEXT_PRIMARY,
             va="top", linespacing=1.25)
    subtitle_y = 0.955 - 0.046 * size / 26 * (title.count("\n") + 1) - 0.022
    fig.text(0.085, subtitle_y, subtitle, fontsize=13.5, color=viz.TEXT_SECONDARY,
             va="top", linespacing=1.5)


def _footer(fig, lang: dict, note: str, index: str) -> None:
    fig.text(0.085, 0.078, note, fontsize=10.5, color=viz.TEXT_MUTED, va="bottom", linespacing=1.6)
    fig.text(0.085, 0.032, lang["handle"], fontsize=10.5, color=viz.TEXT_MUTED, va="bottom")
    fig.text(0.915, 0.032, index, fontsize=10.5, color=viz.TEXT_MUTED, va="bottom", ha="right")


def _save(fig, lang: dict, name: str) -> Path:
    directory = SOCIAL_DIR / lang["dir"]
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.png"
    # savefig.bbox is forced back to "standard" in main(): the project style sets
    # "tight", which crops the card and breaks the 4:5 frame Instagram expects.
    fig.savefig(path, dpi=CARD_DPI, facecolor=viz.SURFACE)
    plt.close(fig)
    return path


def card_depth_vs_year(df: pd.DataFrame, lang: dict) -> Path:
    """Card 1 — the whole study in one scatter: newer units, deeper water."""
    copy = lang["card1"]
    fig = _card()
    _headline(fig, copy["title"], copy["subtitle"])
    ax = fig.add_axes((0.155, 0.215, 0.77, 0.505))

    plot = df.dropna(subset=["water_depth_m", "startup_year"])
    for name, chunk in plot.groupby("platform_group"):
        ax.scatter(
            chunk["startup_year"],
            chunk["water_depth_m"],
            s=90,
            c=viz.PLATFORM_GROUP_COLORS.get(name, viz.CATEGORICAL_ALLPAIRS[0]),
            marker=viz.PLATFORM_GROUP_MARKERS.get(name, "o"),
            alpha=0.88,
            linewidths=1.6,
            edgecolors=viz.SURFACE,
            label=lang["platform_labels"].get(name, name),
            zorder=3,
        )
    ax.set_axisbelow(True)
    ax.set_xlabel(copy["xlabel"], fontsize=12)
    ax.set_ylabel(copy["ylabel"], fontsize=12)
    ax.tick_params(labelsize=11)
    ax.legend(loc="upper left", fontsize=11.5, handletextpad=0.4, borderaxespad=0.8)
    ax.invert_yaxis()  # depth grows downwards, the way it does at sea

    _footer(fig, lang, copy["note"], "1 / 3")
    return _save(fig, lang, copy["file"])


def card_cohorts(df: pd.DataFrame, lang: dict) -> Path:
    """Card 2 — the same shift as a median per five-year cohort."""
    copy = lang["card2"]
    fig = _card()
    _headline(fig, copy["title"], copy["subtitle"])
    ax = fig.add_axes((0.155, 0.215, 0.77, 0.505))

    plot = df.dropna(subset=["water_depth_m", "startup_year"]).copy()
    plot["cohort"] = (plot["startup_year"] // 5 * 5).astype(int)
    medians = plot.groupby("cohort")["water_depth_m"].median()

    ax.plot(medians.index, medians.values, color=viz.CATEGORICAL[0], linewidth=2.6, zorder=3)
    ax.scatter(medians.index, medians.values, s=90, color=viz.CATEGORICAL[0], zorder=4,
               edgecolors=viz.SURFACE, linewidths=1.6)
    # Direct labels only on the ends and on the cohort where the step happens.
    for cohort in (medians.index.min(), 2000, medians.index.max()):
        value = medians.loc[cohort]
        ax.annotate(
            f"{value:,.0f} m".replace(",", lang["thousands"]),
            (cohort, value),
            textcoords="offset points",
            xytext=(0, 14),
            ha="center",
            fontsize=12,
            color=viz.TEXT_SECONDARY,
        )
    ax.set_xlabel(copy["xlabel"], fontsize=12)
    ax.set_ylabel(copy["ylabel"], fontsize=12)
    ax.tick_params(labelsize=11)
    ax.set_ylim(-150, medians.max() * 1.22)
    ax.set_xlim(medians.index.min() - 7, medians.index.max() + 7)

    _footer(fig, lang, copy["note"], "2 / 3")
    return _save(fig, lang, copy["file"])


def card_not_confirmed(lang: dict) -> Path:
    """Card 3 — the results that did not come out the way one would expect."""
    copy = lang["card3"]
    fig = _card()
    _headline(fig, copy["title"], copy["subtitle"], size=24)

    y = 0.735
    for i, (question, answer) in enumerate(copy["items"]):
        fig.lines.append(
            plt.Line2D(
                [0.085, 0.085], [y - 0.115, y + 0.012],
                transform=fig.transFigure,
                color=viz.CATEGORICAL_ALLPAIRS[i],
                linewidth=3.5,
                solid_capstyle="round",
            )
        )
        fig.text(0.125, y, question, fontsize=16, fontweight="bold", color=viz.TEXT_PRIMARY, va="top")
        fig.text(0.125, y - 0.037, answer, fontsize=12.5, color=viz.TEXT_SECONDARY, va="top", linespacing=1.6)
        y -= 0.205

    _footer(fig, lang, copy["note"], "3 / 3")
    return _save(fig, lang, copy["file"])


def main() -> None:
    viz.set_style()
    plt.rcParams["savefig.bbox"] = "standard"
    df = pd.read_csv(DATA)
    for code in LANGUAGES:
        lang = TEXT[code]
        for path in (card_depth_vs_year(df, lang), card_cohorts(df, lang), card_not_confirmed(lang)):
            print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
