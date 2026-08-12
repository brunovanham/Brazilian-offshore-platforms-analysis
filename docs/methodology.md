# Methodology

This document records the decisions behind the analysis: what was done to the data, why,
and what each choice costs. It is meant to be read alongside the notebooks rather than
instead of them.

## 1. Source

One file: `data/raw/dados-abertos-plataformas-operacao.csv`, an open dataset of offshore
production installations operating in Brazil. 79 records, 13 columns, published in
Portuguese.

The raw file is committed unmodified and is never written to. Everything downstream reads
it and produces new files.

## 2. Cleaning decisions

### Column names

The bracketed Portuguese headers are mapped once, in `src/data_processing.py`, so that
every notebook uses the same vocabulary. The mapping is a dictionary, not a positional
rename, so a change in column order in a future version of the source file would surface
as a `KeyError` rather than as silently shifted data.

### Numeric conversion

Coordinates arrive as text with a decimal comma (`"-24,55964917"`). The converter strips
a thousands separator, swaps the decimal comma for a point, and returns `NaN` for an
empty cell. Empty never becomes zero.

### Validity rules

Three rules, each of which produces a *missing* value rather than a substitute:

| Rule | Rationale | Effect on this file |
|---|---|---|
| Water depth ≤ 0 → missing | A depth of zero is not a measurement | 1 value removed (FPSO Frade) |
| Start-up year outside 1960–2030 → missing | Outside the plausible range for an operating unit | 0 values removed |
| Coordinate outside the Brazilian offshore bounding box → missing | Unusable for mapping | 0 values removed |
| Capacity exactly 0 → missing | "Zero reported" and "not reported" are the same statement here | 0 values removed |

### What was deliberately *not* cleaned

Three water depths look like years: 1890, 1900 and 1985. A naive rule ("values in the
1900–2000 range in a depth column are probably misplaced years") would remove all three.
They belong to FPSO Alexandre de Gusmão, FPSO Almirante Barroso and FPSO Almirante
Tamandaré — all Santos Basin pre-salt units, where depths near 2000 m are normal. They
are depths and they are kept.

This is the general posture: a rule that would remove real data is worse than the noise
it removes.

### Missing capacity is never imputed

16 units report no oil capacity and 15 report no gas capacity. The gaps are concentrated
in fixed jackets and caissons, which plausibly route production to a processing host
rather than processing it themselves — but the dataset does not say that, so no value is
inferred from it. Every analysis that uses capacity reports the `n` it actually ran on.

**The gaps are not random.** Capacity coverage is 100% for FPSOs, 86% for
semi-submersibles, 31% for fixed jackets and 0% for caissons and the single TLP. Any
analysis restricted to complete rows — the PCA and the clustering — is therefore an
analysis of the processing fleet, and under-represents shallow fixed platforms. This is
stated in both notebooks rather than left for the reader to notice.

### Derived columns

| Column | How it is built |
|---|---|
| `platform_type` | Short label mapped from the official classification |
| `platform_group` | The two fixed variants merged, for charts where five categories cannot be coloured apart reliably |
| `is_floating` | True for everything that is not a fixed platform |
| `operator_short` | Legal suffixes trimmed, casing fixed for known acronyms |
| `n_fields` | Count of fields listed in the field cell |
| `platform_age_years` | Latest start-up year in the file minus the unit's start-up year |

`platform_age_years` is anchored to the newest start-up year in the dataset (2026) rather
than to the current date, so re-running the notebooks next year does not change the
numbers.

## 3. Statistical choices

**Both Pearson and Spearman are reported** for every pair. Pearson answers "how close to a
straight line", Spearman answers "how consistently monotonic". They disagree here, and
the disagreement is the finding: every pair involving gas capacity has a near-zero
Pearson coefficient and a Spearman coefficient above 0.5, because one shallow-water gas
platform carries a capacity two orders of magnitude above the rest.

**Mann-Whitney U** is used for group comparisons rather than a t-test. The samples are
small, skewed and unequal in size, and the medians are the statistic of interest.

**Pairwise complete cases.** Correlations are computed on the units that report both
variables, and the `n` is reported next to every coefficient rather than in a footnote.

**No multiple-comparison correction is applied.** The number of tests is small and they
are exploratory; the p-values should be read as descriptive, not as decisions.

## 4. The exploratory indices

Both indices are **created for this analysis** and are labelled as such everywhere,
including on the figures.

### Why percentile ranks

Barrels per day, thousand cubic metres per day and metres are not comparable quantities,
and raw values would let a single very large unit set the scale. Percentile ranks put
everything on a common 0–100 footing.

The cost is that the scores are **relative to this file**. Adding or removing
installations changes every score. They cannot be compared against another dataset, or
against a future version of this one.

### Why the weights are 50/25/25

Water depth carries half because it is the physical characteristic of the operating
environment, and the two capacity terms split the remainder so that neither dominates.
That is a judgement, and it is tested rather than defended: three weighting scenarios are
compared in notebook 06.

The scenarios agree closely (Spearman 0.97–0.99 between rankings, median movement 4
places out of 62). This is robustness to small changes in the weights. The three
scenarios only shift weight between depth and capacity, and those are correlated in this
dataset, so the ranking has limited room to move. A genuinely different weighting — depth
at zero — would produce a different ordering.

### Missing inputs

A unit missing any required input is left unscored. Averaging one available percentile
with a missing one would treat "not reported" as a value.

## 5. PCA

Standardised first, because the four variables differ by orders of magnitude in scale.
Run on the 62 units with all four variables reported.

Components are interpreted only after their loadings are read. PC1 (54%) turned out to be
a depth / recency / oil-capacity axis; PC2 (26%) is gas capacity almost alone. Neither
name was chosen in advance.

## 6. Clustering

K-Means on the same four standardised variables and the same 62 units. `random_state=42`
and `n_init=50` in both the k-selection loop and the final fit, so the evaluation table
and the fitted labels come from the same runs.

**k = 4 was chosen for descriptive reasons, not statistical ones.** The silhouette score
prefers k = 2 (0.54) and k = 3 (0.53) over k = 4 (0.38). At every k tested, the single gas
platform takes a cluster of its own, leaving the remaining clusters to divide a
continuum. k = 4 was used because it separates recent Santos pre-salt units from
mid-generation Campos deepwater units, at a cost of about 0.15 of silhouette.

Cluster names are derived in code from the profile statistics — the highest median gas
capacity becomes the gas cluster, the rest are ordered by median depth — rather than
hard-coded against label numbers, which K-Means assigns arbitrarily.

The honest summary of the clustering: it describes a gradient, not a set of natural
groups. The mid-generation cluster's mean silhouette of 0.15 says so numerically.

## 7. Visualization rules

All figures go through `src/visualization.py` so the chart set reads as one system.

- A fixed categorical colour order, assigned in sequence and never recycled.
- Scatter plots and maps use a shorter four-colour list, because a longer one cannot be
  kept distinguishable under colour-vision deficiency when any two marks can appear side
  by side. Where five platform types would be needed, the coarser `platform_group` is
  used instead.
- Category identity is carried by **shape as well as colour**, so no reading depends on
  colour alone.
- Colour follows the entity, never its rank: a chart filtered to a subset does not repaint
  the survivors.
- Magnitude uses a single-hue light-to-dark ramp; the correlation matrix uses a diverging
  scale with a neutral grey midpoint, because the sign of a correlation is meaningful.
- One y-axis per chart. Counts and barrels per day are shown as two separate charts, never
  as one chart with two scales.
- Every figure has a CSV counterpart in `outputs/tables/`.
- Sample sizes and units are written on the figure, not left to the caption.

## 8. Reproducibility

- `random_state=42` in the PCA and the clustering.
- `platform_age_years` anchored to the dataset, not to today's date.
- Notebook 01 writes the processed CSV that every other notebook reads; notebooks 02–08
  are independent of one another and can be run in any order after 01.
- Notebooks are committed with their outputs, so the results can be read without running
  anything.

## 9. What this analysis cannot tell you

- Actual production. Only installed capacity is in the file.
- Engineering complexity. Water depth is one dimension of it, not the whole of it.
- Technology level. Age is not a proxy for it.
- Causation. Every relationship reported here is an association within a single snapshot
  of operating installations.
- Anything about installations not in the file, including decommissioned units and units
  under construction.
