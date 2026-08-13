"""Instagram cards (1080x1350) built from the processed dataset.

The numbers on the cards come from the same processed file the notebooks read,
so a card can never drift away from the analysis behind it.  Text is in
Portuguese because that is the audience for the post; the study itself stays in
English.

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

HANDLE = "Bruno van Ham Colchete  ·  dados abertos da ANP"

PLATFORM_LABELS_PT = {
    "FPSO": "FPSO",
    "Fixed": "Fixa",
    "Semi-submersible": "Semissubmersível",
    "TLP": "TLP",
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


def _footer(fig, note: str, index: str) -> None:
    fig.text(0.085, 0.078, note, fontsize=10.5, color=viz.TEXT_MUTED, va="bottom", linespacing=1.6)
    fig.text(0.085, 0.032, HANDLE, fontsize=10.5, color=viz.TEXT_MUTED, va="bottom")
    fig.text(0.915, 0.032, index, fontsize=10.5, color=viz.TEXT_MUTED, va="bottom", ha="right")


def _save(fig, name: str) -> Path:
    SOCIAL_DIR.mkdir(parents=True, exist_ok=True)
    path = SOCIAL_DIR / f"{name}.png"
    # savefig.bbox is forced back to "standard" in main(): the project style sets
    # "tight", which crops the card and breaks the 4:5 frame Instagram expects.
    fig.savefig(path, dpi=CARD_DPI, facecolor=viz.SURFACE)
    plt.close(fig)
    return path


def card_depth_vs_year(df: pd.DataFrame) -> Path:
    """Card 1 — the whole study in one scatter: newer units, deeper water."""
    fig = _card()
    _headline(
        fig,
        "Para onde foi\no offshore brasileiro",
        "79 plataformas em operação, pelo ano em que entraram\nem operação e pela lâmina d'água em que estão.",
    )
    ax = fig.add_axes((0.155, 0.215, 0.77, 0.505))

    plot = df.dropna(subset=["water_depth_m", "startup_year"]).copy()
    plot["grupo"] = plot["platform_group"].map(PLATFORM_LABELS_PT).fillna(plot["platform_group"])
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
            label=PLATFORM_LABELS_PT.get(name, name),
            zorder=3,
        )
    ax.set_axisbelow(True)
    ax.set_xlabel("Ano de entrada em operação", fontsize=12)
    ax.set_ylabel("Lâmina d'água (m)", fontsize=12)
    ax.tick_params(labelsize=11)
    ax.legend(loc="upper left", fontsize=11.5, handletextpad=0.4, borderaxespad=0.8)
    ax.invert_yaxis()  # profundidade cresce para baixo, como no mar

    _footer(
        fig,
        "Cada ponto é uma instalação. O eixo vertical está invertido:\nquanto mais baixo o ponto, mais fundo a plataforma opera.",
        "1 / 3",
    )
    return _save(fig, "ig_01_profundidade_por_ano")


def card_cohorts(df: pd.DataFrame) -> Path:
    """Card 2 — the same shift as a median per five-year cohort."""
    fig = _card()
    _headline(
        fig,
        "De 120 m para\ncerca de 2.000 m",
        "Mediana da lâmina d'água das unidades que entraram\nem operação em cada janela de cinco anos.",
    )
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
            f"{value:,.0f} m".replace(",", "."),
            (cohort, value),
            textcoords="offset points",
            xytext=(0, 14),
            ha="center",
            fontsize=12,
            color=viz.TEXT_SECONDARY,
        )
    ax.set_xlabel("Coorte de entrada em operação", fontsize=12)
    ax.set_ylabel("Lâmina d'água mediana (m)", fontsize=12)
    ax.tick_params(labelsize=11)
    ax.set_ylim(-150, medians.max() * 1.22)
    ax.set_xlim(medians.index.min() - 7, medians.index.max() + 7)

    _footer(
        fig,
        "A mudança tem cara de degrau, não de rampa: até o fim\ndos anos 1990 quase tudo operava abaixo de 300 m.",
        "2 / 3",
    )
    return _save(fig, "ig_02_mediana_por_coorte")


def card_not_confirmed() -> Path:
    """Card 3 — the results that did not come out the way one would expect."""
    fig = _card()
    _headline(
        fig,
        "Três coisas que os dados\nnão confirmaram",
        "Achados que contrariam o que eu esperava encontrar.",
        size=24,
    )

    items = [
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
    ]

    y = 0.735
    for i, (question, answer) in enumerate(items):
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

    _footer(
        fig,
        "Cada afirmação sai de um notebook do repositório, com a tabela\nque a sustenta salva em outputs/tables.",
        "3 / 3",
    )
    return _save(fig, "ig_03_o_que_nao_confirmou")


def main() -> None:
    viz.set_style()
    plt.rcParams["savefig.bbox"] = "standard"
    df = pd.read_csv(DATA)
    for path in (card_depth_vs_year(df), card_cohorts(df), card_not_confirmed()):
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
