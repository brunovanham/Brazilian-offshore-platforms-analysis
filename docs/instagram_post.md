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

## Legenda em primeira pessoa (relato da semana)

A versão mais pessoal, contando o processo em vez do resultado. É a que soa menos como
divulgação, porque começa pela parte chata.

> Desde segunda eu venho tentando achar uma aplicação de verdade para os dados abertos da
> ANP. Baixei o arquivo das plataformas offshore em operação achando que sairia alguma
> coisa rápida e passei um bom tempo só arrumando o básico: nome de coluna entre colchetes,
> vírgula no lugar do ponto nas coordenadas, uma unidade com lâmina d'água zero.
>
> Quando deu para plotar, apareceu a coisa que me prendeu o resto da semana. A profundidade
> em que as plataformas entram em operação não subiu numa rampa, subiu num degrau. Até o fim
> dos anos 1990 quase tudo operava abaixo de 300 m; depois de 2015 a mediana está perto de
> 2.000 m. São 79 instalações, de 1966 a 2026.
>
> Aí tentei confirmar duas ou três coisas que eu achava óbvias e não consegui. Achava que
> Santos teria capacidade de óleo claramente maior que Campos: é mais funda e mais nova,
> sim, mas na capacidade a diferença não passou no teste. Achava também que as plataformas
> se separariam em grupos bem definidos, e o que apareceu foi um gradiente.
>
> Não é conclusão sobre o setor, é o que este arquivo mostra. Se você trabalha com isso e
> vir algo que não fecha, me fala — é justamente o tipo de comentário que eu quero.
>
> Dados abertos da ANP. Notebooks, tabelas e um dashboard interativo no link da bio.

### O mesmo relato em inglês

> I have spent this week trying to find a real use for the ANP open data. I pulled the file
> of offshore platforms in operation expecting something quick, and spent a good while just
> fixing the basics: column names in brackets, commas where the decimal points should be,
> one unit with a water depth of zero.
>
> Once it was plottable, one thing held my attention for the rest of the week. The depth at
> which platforms enter operation did not rise as a slope, it rose as a step. Until the late
> 1990s almost everything operated below 300 m; after 2015 the median sits close to 2,000 m.
> 79 installations, 1966 to 2026.
>
> Then I tried to confirm two or three things I assumed were obvious and could not. I
> expected Santos to have a clearly higher oil capacity than Campos: it is deeper and newer,
> yes, but on capacity the difference did not survive the test. I also expected platforms to
> fall into well-defined groups, and what came out was a gradient.
>
> This is not a conclusion about the industry, it is what this one file shows. If you work
> with this and something looks off, tell me — that is exactly the comment I am after.
>
> ANP open data. Notebooks, tables and an interactive dashboard in the bio link.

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
