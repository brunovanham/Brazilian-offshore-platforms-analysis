# Brazilian Offshore Platforms — Data Analysis & Data Science

**Author:** Bruno van Ham Colchete — Data Scientist

## Overview

This project explores the characteristics and evolution of the offshore production
platforms operating in Brazil.

The analysis uses an open dataset of offshore installations, with location, basin,
operator, platform type, water depth, start-up year and production capacity for each
unit.

The idea is not to produce charts, but to understand how the Brazilian offshore
environment has changed over time and to identify patterns in the existing
infrastructure.

The project combines data cleaning, exploratory analysis, visualization, statistical
testing, geospatial analysis, feature engineering, exploratory indices, sensitivity
analysis, principal component analysis and clustering.

**➜ [Open the interactive dashboard](https://brunovanham.github.io/Brazilian-offshore-platforms-analysis/)**
— every chart cross-filtered by basin and platform type, with the full 79-row record.

![Water depth against start-up year](outputs/figures/03_depth_vs_startup_year.png)

## What the data says

79 operating installations, 13 operators, 5 basins, start-up years from 1966 to 2026.

| Question | What this dataset shows |
|---|---|
| Has offshore development moved into deeper water? | Yes, and strongly. Start-up year and water depth correlate at Pearson 0.69 / Spearman 0.67. Median depth of the units entering operation rose from about 120 m in the 1980s to about 2000 m after 2015. |
| Are newer platforms bigger? | Partly. Depth and oil capacity correlate (Pearson 0.57), but the relationship flattens above roughly 1500 m: a straight-line fit explains 32% of the variation. The deepest units are not the largest ones. |
| How does Santos compare with Campos? | Santos is deeper (median 2070 m against 670 m) and newer (median start-up 2018 against 2008), both differences highly significant. Its oil capacity advantage is **not** significant (p = 0.14). |
| How has the type of installation changed? | Fixed platforms belong to the 1980s and 1990s. Of the 17 installations that entered operation from 2020 onward, 16 are FPSOs. |
| Is the infrastructure concentrated? | Yes. One operator holds 66% of the installations and 84% of the installed oil capacity (HHI 7119 on capacity). |
| Do platforms form natural groups? | Not cleanly. K-Means finds a gradient rather than separate populations, and one "cluster" is a single gas platform. |

Every one of these statements is reproduced by a notebook in this repository, and the
tables behind them are in `outputs/tables/`.

## Project questions

**Offshore development**
- How has operating water depth changed over time?
- Are newer platforms operating in deeper waters?
- How has the type of offshore installation changed over the years?

**Production capacity**
- Is production capacity related to water depth?
- Are newer platforms generally designed for higher production capacity?
- Which platforms have the highest installed oil and gas production capacity?

**Basins**
- How different are the main Brazilian offshore basins?
- How does Santos Basin compare with Campos Basin?
- Which basins contain the deepest operating installations?
- How is installed production capacity distributed across the basins?

**Operators**
- How many installations are operated by each company?
- How much installed production capacity is associated with each operator?
- Is the offshore infrastructure concentrated among a small number of operators?

**Platform characteristics**
- Are FPSOs generally located in deeper water than fixed platforms?
- How does production capacity vary between platform types?
- Can platforms be grouped based on their operational characteristics?

## Dataset

The original dataset is stored, unmodified, in
`data/raw/dados-abertos-plataformas-operacao.csv`.

| Variable | Description |
|---|---|
| Installation | Offshore unit name |
| Field | Oil and gas field associated with the installation |
| Basin | Brazilian sedimentary basin |
| Operator | Company responsible for the installation |
| Classification | Platform type |
| Water Depth | Water depth in metres |
| Flow System | Main production flow system |
| Start-up Year | Year when the installation started operating |
| Latitude / Longitude | Geographic coordinates |
| Oil Capacity | Oil production capacity in barrels per day |
| Gas Capacity | Natural gas production capacity in thousand m³/d |

The source file is published in Portuguese with bracketed column names, decimal commas
in the coordinates and empty cells where a capacity is not reported. All cleaning and
transformation happens in `01_data_cleaning.ipynb` and writes to
`data/processed/offshore_platforms_clean.csv`.

## Repository structure

```
.
├── README.md
├── index.html            # interactive dashboard, published with GitHub Pages
├── requirements.txt
├── .gitignore
├── LICENSE
│
├── data/
│   ├── raw/
│   │   └── dados-abertos-plataformas-operacao.csv
│   └── processed/
│       └── offshore_platforms_clean.csv
│
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   ├── 03_data_visualization.ipynb
│   ├── 04_geospatial_analysis.ipynb
│   ├── 05_statistical_analysis.ipynb
│   ├── 06_exploratory_indices.ipynb
│   ├── 07_pca_analysis.ipynb
│   └── 08_clustering.ipynb
│
├── src/
│   ├── data_processing.py
│   ├── visualization.py
│   ├── statistics.py
│   ├── indices.py
│   └── social_cards.py    # 4:5 cards for social posts, built from the processed data
│
├── outputs/
│   ├── figures/
│   ├── maps/
│   ├── social/           # 4:5 cards, pt/ and en/
│   └── tables/
│
└── docs/
    ├── methodology.md
    └── instagram_post.md  # caption drafts for the social cards
```

## 1. Data cleaning

The first stage checks the quality and consistency of the original dataset: column name
standardization, numeric and coordinate conversion, missing value identification,
duplicate detection, category standardization, platform type simplification, and
validation of start-up years, water depths and capacities.

Three validity rules are applied, and each turns an impossible value into a **missing**
value rather than into an estimate:

1. a water depth of zero or below is not a measurement (this removes one value, FPSO Frade);
2. a start-up year outside 1960–2030 is a data entry problem;
3. a coordinate outside the Brazilian offshore bounding box is unusable.

One thing deliberately not treated as an error: the water depths that look like years.
FPSO Alexandre de Gusmão (1890 m), Almirante Barroso (1900 m) and Almirante Tamandaré
(1985 m) are Santos Basin pre-salt units, where such depths are normal.

Missing production capacity is never estimated. If the source does not provide a value,
the value stays missing unless a reliable external source is explicitly added to the
project. This avoids creating information that does not exist.

## 2. Exploratory analysis

Number of installations, operators, basins and fields; distribution of platform types,
water depth, start-up year and both capacities; extreme values and unusual observations.

Two facts from this stage shape everything downstream:

- **Water depth is bimodal**, not continuous — a shallow group below 200 m and a
  deepwater group above 1000 m.
- **Capacity reporting is uneven**: complete for FPSOs, 31% for fixed jackets, absent for
  the caissons. Any capacity-based comparison is largely a comparison between floating
  units, and every notebook that makes one says so.

## 3. Offshore development over time

Start-up year → water depth → platform type → production capacity.

![Median depth by cohort](outputs/figures/03_median_depth_by_cohort.png)

The shape is a step rather than a slope. Until the late 1990s almost everything operated
below 300 m; from 2005 the entries move up and spread out. The newest cohort still
contains Campos units in under 1000 m alongside pre-salt units above 2000 m, so the
trend is a shift in the centre of the distribution, not a hard boundary.

## 4. Basin analysis

Platforms grouped by sedimentary basin and compared on count, water depth, capacities,
platform type mix and start-up year, with a dedicated Campos-versus-Santos comparison.

Campos holds the most installations (40), Santos the deepest (median 2070 m). Camamu,
Potiguar and Espírito Santo carry one to three units each, so any statistic computed for
them describes those few units and nothing more.

## 5. Operator analysis

Operators are compared on two separate measures — number of installations and installed
production capacity — kept apart because operating many platforms is not the same as
holding the most capacity. Perenco operates six installations and reports capacity for
one; PRIO Forte operates two and reports the second highest installed capacity outside
Petrobras.

![Operator comparison](outputs/figures/03_operator_comparison.png)

## 6. Geospatial analysis

An interactive map (`outputs/maps/offshore_platforms_map.html`) with platform name,
basin, operator, type, depth, start-up year and both capacities on every marker, sized by
oil capacity; plus a static map for print.

![Platform map](outputs/figures/04_platform_map.png)

## 7. Statistical analysis

Pearson and Spearman correlations for every pair of numeric variables, each reported with
its own sample size, since capacity is missing for about a fifth of the units.

Both coefficients are reported because they disagree in an informative way. Every pair
involving gas capacity has a near-zero or negative Pearson coefficient and a Spearman
coefficient above 0.5 — the work of a single unit, Mexilhão, a shallow-water gas platform
with a capacity two orders of magnitude above the rest. Removing it turns the depth/gas
Pearson coefficient from −0.11 into +0.61 while barely moving Spearman.

Mexilhão is not removed from the dataset. It is named wherever it drives a result.

## 8. Exploratory indices

Two composite metrics, **created for this analysis**. They are not official oil and gas
industry metrics and should not be read as industry standards. Their purpose is to make
relative comparison between the installations in this file easier.

**Production Scale Index**

```
PSI = (oil capacity percentile + gas capacity percentile) / 2
```

0 means the lowest relative production scale in this dataset, 100 the highest. It is a
position relative to the other units in this file, not a measure of actual production.

**Offshore Intensity Index**

```
OII = 0.50 × depth percentile + 0.25 × oil percentile + 0.25 × gas percentile
```

Water depth carries the larger weight because it is the physical characteristic of the
operating environment. The weights are a choice, not a fact, which is why they are tested.

Both indices are built on percentile ranks, and a unit missing any input is left unscored
rather than being given a zero. 63 of 79 units can be scored on PSI, 62 on OII.

## 9. Sensitivity analysis

Three weighting scenarios for the OII:

| Scenario | Depth | Oil | Gas |
|---|---|---|---|
| A | 50% | 25% | 25% |
| B | 40% | 30% | 30% |
| C | 60% | 20% | 20% |

The rankings agree closely: Spearman between any two scenarios is 0.97–0.99, the median
unit moves 4 places out of 62, and the largest movement is 10 places. FPSO Bacalhau
ranks first under all three.

This is robustness to *small* changes in the weights, and the notebook says so: the three
scenarios only shift weight between depth and capacity, and in this dataset those are
themselves correlated, so the ranking has limited room to move.

## 10. Principal component analysis

Four standardised variables — water depth, start-up year, oil capacity, gas capacity — on
the 62 units that report all four.

- **PC1 (54%)** loads about equally on depth (0.61), start-up year (0.57) and oil capacity
  (0.54), and almost not at all on gas (−0.09). Scale and modernity, travelling together.
- **PC2 (26%)** is gas capacity nearly on its own (0.95). Gas does not travel with the rest,
  so it gets its own axis.

The components were named after reading their loadings, not before.

## 11. Platform clustering

K-Means on the same four standardised variables, with k chosen after looking at the elbow
and the silhouette.

![Clusters](outputs/figures/08_clusters_pca.png)

The elbow is soft and the silhouette peaks at k = 2. At every k tested, Mexilhão is placed
in a cluster of its own — a single extreme point takes one cluster and the rest have to
divide a continuum. **k = 4 is used for descriptive reasons rather than statistical ones**,
because it separates recent Santos pre-salt units from mid-generation Campos deepwater
units. That choice costs about 0.15 of silhouette, and the notebook states the trade
openly.

## 12. Cluster profiles

| Cluster | n | Median depth | Median start-up | Median oil capacity | Mean silhouette |
|---|---|---|---|---|---|
| Recent deepwater, large capacity | 32 | 2085 m | 2018 | 169000 bbl/d | 0.55 |
| Mid-generation deepwater | 23 | 1165 m | 2010 | 140000 bbl/d | 0.15 |
| Older shallow-water units | 6 | 116 m | 1984 | 31660 bbl/d | 0.47 |
| Gas-weighted (single unit) | 1 | 172 m | 2011 | 19554 bbl/d | 0.00 |

Cluster names are assigned from the profiles after the fact, and derived in code from the
profile statistics rather than hard-coded against label numbers. They are descriptions of
what each group contains in this dataset, not official industry categories.

The first three are a progression along PC1. The mid-generation cluster has a mean
silhouette of 0.15, meaning its members sit nearly as close to a neighbouring cluster as
to their own — the honest reading is that the clustering cut a gradient into pieces.

## 13. Data visualization

Platform map, water depth timeline, platform type evolution, basin comparison, operator
comparison, capacity rankings, depth versus capacity, PCA projection and cluster views —
all in `outputs/figures/`.

Every figure follows the same rules: a fixed colour order that is never recycled, colour
never encoding rank, category identity carried by shape as well as colour, one axis per
chart (never two y-scales), and a CSV in `outputs/tables/` behind every chart so no
finding depends on telling two colours apart.

## 14. Data quality

Data quality is treated as part of the analysis rather than something to hide. The
project checks missing values, duplicates, unexpected zeros, extreme values, category
consistency, coordinate validity and capacity availability. Results are in
`outputs/tables/01_data_quality_report.csv`.

- No duplicate rows, names or codes.
- One water depth removed as impossible.
- Oil capacity missing for 16 units, gas capacity for 15.
- All 79 coordinate pairs are valid and inside the Brazilian offshore area.

## 15. An important distinction

Three kinds of information are kept separate throughout:

| Kind | Examples |
|---|---|
| **Source data** | water depth, operator, platform type, start-up year, capacity, coordinates |
| **Calculated metrics** | platform age, percentile rank, medians, correlations |
| **Exploratory metrics** | Production Scale Index, Offshore Intensity Index |

Exploratory metrics are labelled as such everywhere they appear, including on the charts.

## 16. Limitations

- The dataset represents the operating installations present in the source file.
- Production capacity is missing for a fifth of them, and the gaps are not random: they
  are concentrated in fixed and wellhead platforms. The PCA and the clustering therefore
  describe the processing fleet, not the whole fleet.
- Installed production capacity is not actual production.
- Water depth alone does not represent engineering complexity.
- Platform age does not directly represent technology level.
- Correlation does not imply causation. Nothing here is a causal claim.
- The custom indices are exploratory tools whose values only mean something relative to
  the other units in this file.
- Clusters are statistical groups, not official offshore classifications.

## 17. Tools

`pandas`, `numpy`, `matplotlib`, `scikit-learn`, `scipy` and `folium` (interactive map).

The pinned versions are in `requirements.txt`.

## 18. Running the project

```bash
git clone <repository-url>
cd <project-folder>
pip install -r requirements.txt
jupyter notebook
```

Run the notebooks in numerical order, 01 through 08. Notebook 01 writes the processed
dataset that the others read; the rest are independent of each other.

Every result is reproducible: random seeds are fixed (`random_state=42`) in the PCA and
the clustering, and the notebooks in this repository are committed with their outputs.

## 19. Main goal

The goal is to combine domain knowledge, data analysis and data science techniques to
explore Brazilian offshore production infrastructure, with conclusions that can be traced
back to the data.

The project follows one rule:

> Calculated metrics are welcome. Invented source data is not.

## Author

**Bruno van Ham Colchete** — Data Scientist
