# Post do Instagram — carrossel de 3 imagens

Material pronto para publicar o estudo sem parecer anúncio. As imagens estão em
`outputs/social/pt/` (e as mesmas em inglês em `outputs/social/en/`), em 1080x1350
(4:5, o formato que o Instagram mostra maior no feed), e são geradas por
`src/social_cards.py` a partir do mesmo arquivo processado que os notebooks leem — se a
análise mudar, basta rodar o script de novo. Um comando gera os dois idiomas.

```bash
python src/social_cards.py
```

## Ordem do carrossel

| Slide | Arquivo (pt) | Arquivo (en) | O que faz |
|---|---|---|---|
| 1 | `pt/ig_01_profundidade_por_ano.png` | `en/ig_01_depth_by_startup_year.png` | A imagem de capa: cada plataforma pelo ano de entrada e pela profundidade. |
| 2 | `pt/ig_02_mediana_por_coorte.png` | `en/ig_02_median_depth_by_cohort.png` | O mesmo movimento resumido: de 120 m para cerca de 2.000 m. |
| 3 | `pt/ig_03_o_que_nao_confirmou.png` | `en/ig_03_what_did_not_hold.png` | O que não se confirmou. É o slide que tira o tom de vitrine do post. |

Os dois conjuntos são idênticos em dados e layout; muda o idioma dos títulos, dos eixos e
do rodapé, e o separador de milhar (2.000 m em português, 2,000 m em inglês).

O slide 3 é o que faz o post soar humilde de verdade: mostrar o que não deu certo é mais
convincente do que qualquer frase dizendo que você é humilde.

## Legenda principal

> Passei um tempo com os dados abertos das plataformas offshore em operação no Brasil — 79
> instalações, 13 operadoras, ano de entrada em operação de 1966 a 2026 — só para entender
> como esse parque mudou ao longo do tempo.
>
> A coisa que mais me chamou atenção: a profundidade em que as unidades entram em operação
> não subiu numa rampa, subiu num degrau. Até o fim dos anos 1990 quase tudo operava abaixo
> de 300 m. Depois de 2015, a mediana está perto de 2.000 m.
>
> Também tentei confirmar algumas coisas que eu achava óbvias e não consegui. Santos é bem
> mais funda e mais nova que Campos, mas a vantagem em capacidade de óleo não passou no
> teste (p = 0,14). E o agrupamento das plataformas não separou grupos limpos: o que
> apareceu foi um gradiente.
>
> Nada aqui é conclusão sobre o setor. É o que este arquivo específico mostra, com as
> limitações no repositório. Se você trabalha com isso e vir algo que não fecha, comenta —
> quero mesmo saber.
>
> Dados abertos da ANP. Notebooks, tabelas e um dashboard interativo no link da bio.

## Versão curta

> Peguei os dados abertos das 79 plataformas offshore em operação no Brasil para ver como
> esse parque mudou desde 1966.
>
> O que achei mais interessante é que a mudança tem cara de degrau, não de rampa: até o fim
> dos anos 1990 quase tudo operava abaixo de 300 m; depois de 2015 a mediana está em torno
> de 2.000 m.
>
> No último slide estão três coisas que eu esperava confirmar e não confirmei.
>
> Dados abertos da ANP, análise e dashboard no link da bio. Correções são bem-vindas.

## Versão bem curta (se preferir quase nada de texto)

> 79 plataformas offshore em operação no Brasil, pelo ano em que entraram e pela
> profundidade em que operam. A mudança foi um degrau, não uma rampa.
>
> No último slide, o que os dados não confirmaram. Dados abertos da ANP, link na bio.

## Texto alternativo (alt text)

Vale preencher em Configurações avançadas → Escrever texto alternativo:

1. Gráfico de dispersão das 79 plataformas offshore brasileiras por ano de entrada em
   operação e lâmina d'água, mostrando unidades recentes em águas muito mais profundas.
2. Gráfico de linha da lâmina d'água mediana por coorte de cinco anos, subindo de cerca de
   120 m nos anos 1980 para cerca de 2.000 m depois de 2015.
3. Cartão de texto com três resultados que não se confirmaram na análise.

## Hashtags

Poucas e específicas funcionam melhor do que uma parede de tags genéricas:

```
#dadosabertos #cienciadedados #análisededados #offshore #petroleoegas #python #anp
```

## O que evitar para o post não soar como autopromoção

- Não abra com "estou muito feliz em compartilhar" nem com emoji de foguete.
- Não chame o resultado de insight, revolução ou game changer. Descreva o que apareceu.
- Não transforme correlação em causa: nada no estudo é causal, e o post não deve sugerir
  que é.
- Não omita o tamanho da amostra. São 79 instalações, e a capacidade está faltando em um
  quinto delas.
- Uma pergunta aberta no fim convida conversa; uma chamada para clicar no link soa como
  anúncio. O link na bio já resolve.
