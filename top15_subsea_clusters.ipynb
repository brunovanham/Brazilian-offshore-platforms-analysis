# 🌊 Clusterização das Top 15 do Mercado Subsea

Análise de data science que fiz para responder uma pergunta simples que ninguém responde direito:
**quem compete com quem, de verdade, no mercado subsea?**

Todo mundo trata "mercado subsea" como bloco único. Não é. Tem empresa de navio, empresa de
árvore de natal molhada, empresa de cabo e gigante diversificado. Então montei uma matriz de
características das 15 maiores e deixei o algoritmo revelar os grupos estratégicos.

![Clusters](images/02_clusters_pca.png)

## Resultados (k=6, escolhido por silhueta)

| Cluster | Grupo estratégico | Empresas |
|---|---|---|
| 0 | 🏭 Integrado full-scope | TechnipFMC |
| 1 | 🧰 Equipamentos / diversificados | SLB (OneSubsea), Baker Hughes, Aker Solutions, NOV, Halliburton, Innovex |
| 2 | 🚢 Donos de frota (instalação SURF) | **Subsea7, Saipem**, DOF Group |
| 3 | 🎯 Serviços e intervenção | Oceaneering, Helix Energy |
| 4 | ⚓ Frota sem escala subsea | McDermott |
| 5 | 🔌 Especialistas em cabos | Prysmian, Nexans |

**O achado que mais gosto:** a análise quantifica por que a fusão **Subsea7 + Saipem (Saipem7,
prevista para fechar no 2º semestre de 2026)** faz sentido industrial — são os perfis mais
próximos do setor em qualquer métrica que eu use. O dendrograma mostra isso visualmente:

![Dendrograma](images/03_dendrograma_ward.png)

## Testes de robustez (a parte que separa análise de achismo)

Antes de publicar, eu mesmo ataquei o estudo de três formas:

1. **Leave-one-feature-out** — removi uma variável por vez e comparei os grupos com
   Adjusted Rand Index: **ARI médio de 0,73** (mínimo 0,44 removendo `sps`).
   A estrutura não depende de uma feature só.
2. **Monte Carlo nas estimativas** — perturbei minhas estimativas (`pct_subsea`, `frota`)
   em ±20% por 300 rodadas: **estabilidade média de 90,1%**. Mais estáveis: TechnipFMC,
   Oceaneering, Helix, DOF, Subsea7. Fronteiriças (declaro como tal): McDermott,
   Aker Solutions, SLB.
3. **Distância de Gower** — refiz a clusterização hierárquica com a métrica correta para
   dados mistos (contínuos + binários), implementada na mão. Os grupos principais se mantêm:

![Gower](images/04_dendrograma_gower.png)

## Estrutura do repo

```
├── analise.py                      # pipeline completo (roda em ~10s)
├── top15_subsea_clusters.ipynb     # versão notebook (Colab-ready)
├── data/
│   └── top15_subsea_clusters.csv   # matriz + clusters + estabilidade
├── images/                         # todos os gráficos em 150 dpi
└── requirements.txt
```

## Como rodar

```bash
pip install -r requirements.txt
python analise.py
```

## Fontes e ressalvas (transparência total)

- **Receitas**: relatórios anuais 2025, arredondadas — receita do **grupo**, não só subsea
- **% subsea, frota, flags de escopo**: minhas estimativas a partir de Mordor Intelligence,
  Spherical Insights (jun–jul/2026) e páginas das empresas. A base é editável — se você
  tem números melhores, abre um PR 😉
- Fato de contexto: as top 5 (TechnipFMC, Subsea7, Aker Solutions, Baker Hughes, SLB OneSubsea)
  concentram **58% do valor de EPCI global** (Mordor Intelligence, 2025)
- Análise **exploratória e descritiva**: clusterização é sensível às features escolhidas.
  Trocar a lista `features` muda os grupos — isso não é bug, é a parte divertida.

## Stack

Python · pandas · scikit-learn (K-Means, PCA, silhueta, ARI) · scipy (Ward, Gower manual) · matplotlib
