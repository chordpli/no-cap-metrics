# Glossário

A fonte dos termos usados nos relatórios em português do Brasil. `scripts/fill.py` lê esta tabela. Ele envolve a primeira ocorrência de uma palavra de "Buscar" em cada seção com uma dica sublinhada em pontilhado que mostra a definição, e a macro `{{glossary}}` lista os termos que aparecem no texto.
`scripts/check` avisa quando uma palavra de "Evitar" aparece no texto.

- Termo preferido: o único nome que o relatório usa para o conceito. Inglês: o nome original em inglês.
- Buscar: as formas como aparecem no texto, separadas por vírgulas. Maiúsculas e minúsculas contam e a forma mais longa vence.
- Evitar: nomes concorrentes que se usam para o mesmo conceito (sinônimos, decalques, palavras vagas). Nunca uma palavra que também está em Buscar. Vazio quando não há.
- Princípios: IDs em `references/knowledge/`.
- Palavras da skill são rótulos definidos por esta skill. O texto não as explica; a dica e a lista de termos explicam.

## Métricas e estrutura

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| North Star Metric | North Star Metric | A métrica única em torno da qual o time se alinha. Ela reflete o valor que o cliente recebe e o resultado do negócio. | North Star Metric, North Star | Northstar | T06 |
| métrica de entrada | driver metric, input metric | Uma métrica que o time move diretamente para fazer subir a North Star Metric ou uma métrica-alvo. | métrica de entrada, métricas de entrada | métrica impulsionadora, métrica direcionadora | T07, D07 |
| métrica-alvo | goal metric | A métrica pela qual a decisão é julgada. Em um experimento, ela é definida antes do início. | métrica-alvo, métricas-alvo | métrica principal, métrica de sucesso | D07, X30 |
| métrica de guardrail | guardrail metric | Uma métrica que não pode piorar enquanto a métrica-alvo sobe. Se piorar, o relatório avisa separado do veredito. | métrica de guardrail, métricas de guardrail, guardrail, guardrails | métrica de segurança, métrica de proteção | D07 |
| OMTM | One Metric That Matters | A métrica única usada no veredito no estágio atual do negócio. | OMTM, One Metric That Matters |  | D14 |
| árvore de métricas | metric tree | Uma árvore que divide uma métrica grande em produtos e somas. Serve para achar qual ramo se moveu. | árvore de métricas, árvores de métricas |  | T08 |
| funil | funnel | As etapas da visita ao cadastro, à ativação e à compra, e a parcela de usuários que resta em cada etapa. | funil, funis |  | D25 |
| AARRR | acquisition, activation, retention, revenue, referral | Um framework que divide as métricas de produto em cinco estágios: aquisição, ativação, retenção, receita e indicação. | AARRR | métricas pirata | D11 |
| ativação | activation | O estado em que um usuário cadastrado vive pela primeira vez o valor central do produto. O time define o que conta como ativação. | ativação |  | V07 |
| taxa de conversão | conversion rate (CVR) | Dos usuários que entraram em uma etapa, a parcela que passou para a próxima. | taxa de conversão, taxas de conversão, CVR | índice de conversão | D25 |
| canal de aquisição | acquisition channel (paid, owned, referral, direct) | A forma como o usuário chegou. Pago é mídia paga e próprio são os canais da própria empresa. Referência são outros sites e links compartilhados, e direto é tráfego sem origem conhecida. | canal de aquisição, canais de aquisição, canal pago, canais pagos, mídia paga, canal próprio, canais próprios, tráfego de referência, tráfego direto |  | M18 |
| dark social | dark social | Visitas vindas de links compartilhados por aplicativos de mensagem e e-mail que não deixam origem e são contadas como diretas. | dark social |  | M18 |
| HEART | Happiness, Engagement, Adoption, Retention, Task success | Um framework para escolher métricas de experiência do usuário na ordem objetivos, sinais, métricas. | HEART |  | T15, D10 |

## Atividade e retenção

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| WAU | weekly active users | O número de usuários ativos pelo menos uma vez na semana. Diga o que conta como atividade. | WAU, usuários ativos semanais | usuários semanais | T13 |
| DAU/MAU | DAU/MAU ratio | A parcela média dos usuários ativos no mês que aparecem em um dia. Mostra com que frequência as pessoas voltam. | DAU/MAU, stickiness |  | T14 |
| L28 | L28 (days active in last 28 days) | A distribuição de quantos dos últimos 28 dias cada usuário esteve ativo. Mostra os usuários frequentes melhor do que DAU/MAU sozinho. | L28, L7 |  | T14 |
| novos, retidos, reativados | new, retained, resurrected | Usuários ativos divididos entre os que vieram pela primeira vez no período, os que também vieram no período anterior e os que voltaram depois de uma pausa. | usuários novos, usuários reativados, reativados |  | T13 |
| quick ratio | quick ratio | (novos + reativados) / perdidos. Acima de 1, entram mais usuários do que saem. | quick ratio |  | T13 |
| coorte | cohort | Um grupo de usuários que entrou no mesmo período. A retenção é acompanhada coorte a coorte. | coorte, coortes |  | D20, V09 |
| retenção D7 | D7 retention | A parcela de usuários que voltou no dia 7 (ou em até 7 dias) depois de entrar. Diga se é N-day, unbounded (a qualquer momento depois desse dia) ou por faixa. | retenção D7, D7, D1, D30 | sobrevivência de 7 dias | T12 |
| curva de retenção | retention curve | A linha que liga a retenção de uma coorte dia a dia. Se ela se estabiliza em vez de cair a 0, parte dos usuários fica. | curva de retenção, curvas de retenção |  | T10 |
| PMF | product-market fit | O estado em que o produto atende a uma necessidade do mercado, e os usuários ficam e crescem sozinhos. | PMF, product-market fit | product market fit | T10, T11 |
| efeito de mix | mix shift | A taxa geral muda porque a participação de cada grupo muda, enquanto a taxa de cada grupo fica igual. | efeito de mix, mudança de mix, mix shift |  | X43, M08 |

## Estatística e experimentos

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| intervalo de confiança | confidence interval | Se você medisse do mesmo jeito muitas vezes, 95% desses intervalos conteriam o valor real. Todos os intervalos deste relatório são intervalos de confiança de 95%. | intervalo de confiança, intervalos de confiança, IC | margem de erro | X10 |
| intervalo de Wilson | Wilson score interval | Um intervalo de confiança para uma taxa. Nunca fica abaixo de 0, mesmo com amostra pequena ou taxa perto de 0. | Wilson |  | T02 |
| intervalo de Newcombe | Newcombe interval | Um intervalo de confiança para a diferença entre duas taxas. Julgue se este intervalo contém 0, e não se os dois intervalos separados se sobrepõem. | Newcombe, intervalo da diferença |  | T03 |
| regra do 3 | rule of three | Um jeito de estimar o limite superior de 95% como 3/n quando há 0 eventos. | regra do 3 | regra de três | T01 |
| SRM | sample ratio mismatch | O tamanho dos grupos do experimento difere da divisão planejada. Com SRM, as outras métricas não são interpretadas como efeito. | SRM, sample ratio mismatch | desbalanceamento de grupos | X04 |
| efeito mínimo detectável (MDE) | minimum detectable effect | A menor diferença que o tamanho de amostra e o poder escolhidos conseguem detectar. Uma diferença menor quer dizer "não detectada", não "inexistente". | efeito mínimo detectável, MDE | menor diferença detectável | T05 |
| limite de significância prática | practical significance boundary | A diferença que o time combinou atingir antes de mudar uma decisão. Se o time não definiu nenhuma, o valor é uma premissa e leva a marca "(premissa)". | limite de significância prática, significância prática | limiar prático, limite prático, diferença relevante | T05 |
| poder estatístico | statistical power | A probabilidade de um experimento detectar uma diferença quando ela existe. Em geral fica em 80%. | poder estatístico |  | X17, X21 |
| tamanho de amostra | sample size | O número de pessoas necessário em cada grupo do experimento. Sai da taxa de base e do MDE. | tamanho de amostra, tamanhos de amostra, tamanho da amostra, por grupo |  | T04, X19 |
| limiar | threshold | Um número definido de antemão. Se o valor passar dele, a decisão muda. | limiar, limiares | linha de corte | D16 |

## Custo e receita

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| CAC | customer acquisition cost | Investimento em mídia por cliente novo. O CAC pago divide só pelos clientes que vieram de anúncios. O CAC blended divide por todos os clientes novos. | CAC, custo de aquisição de cliente, custo de aquisição |  | M11, M15 |
| payback do CAC | CAC payback period | O número de meses que a margem de contribuição de um cliente leva para pagar o CAC. | payback do CAC, período de payback, payback |  | M14 |
| ROAS | return on ad spend | Receita dividida pelo investimento em mídia. Se usar a receita que a ferramenta de anúncios atribui, inclui receita que teria acontecido sem os anúncios. | ROAS, retorno do investimento em publicidade | ROI de anúncios, retorno sobre investimento em mídia | M20 |
| atribuição | attribution | Dar o crédito de uma conversão a um anúncio ou canal. Conversões atribuídas não são conversões incrementais e em geral ocorrem em maior número. | atribuição, atribuída, atribuídas, atribuído, atribuídos |  | M34 |
| incrementalidade | incrementality, lift | O ganho extra em relação a não ter o anúncio ou a mudança. A incrementalidade é medida com holdout ou experimento. A receita incremental dividida pelo investimento em mídia é o ROAS incremental (iROAS). | incrementalidade, incremental, incrementais, iROAS |  | M30 |
| holdout | holdout group | Um grupo de usuários deixado de fora de propósito de um anúncio ou de uma mudança. É a base para medir incrementalidade. | grupo de holdout, grupos de holdout, holdout, holdouts | hold-out, grupo de retenção | M30, M32 |
| MMM | marketing mix modeling | Um modelo que estima a contribuição de cada canal a partir de séries temporais de investimento e receita por canal. É calibrado com resultados de testes de incrementalidade. | MMM, modelagem de mix de marketing, modelo de mix de marketing | marketing mix modeling | M38, M40 |
| LTV | customer lifetime value | O lucro líquido que um cliente gera ao longo de toda a relação. É calculado com a margem de contribuição, não com a receita. | LTV, CLV, valor da vida útil do cliente | valor do tempo de vida do cliente | V48 |
| margem de contribuição | contribution margin | Receita menos os custos variáveis de cada venda, como custo da mercadoria, taxas e frete. | margem de contribuição |  | S47 |

## Períodos

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| YoY | year over year | Variação em relação ao mesmo período do ano anterior. Para métricas com sazonalidade, julgue por ela e não pelo período anterior. | YoY, ano contra ano, ano a ano |  | X58 |
| período contra período | DoD, WoW, MoM, QoQ | Variação em relação ao dia, semana, mês ou trimestre anterior. Confira se a duração e a composição de dias da semana são iguais. | WoW, MoM, QoQ, período contra período |  | D35, X45 |
| média móvel | moving average | Uma linha feita da média dos últimos dias, que anda um dia por vez. Uma média móvel de 7 dias remove o efeito do dia da semana. | média móvel, médias móveis |  | X59 |
| sazonalidade | seasonality | Altas e baixas que se repetem todo ano, mês ou dia da semana. O índice de dia da semana é a média do dia dividida pela média geral. | sazonalidade, índice de dia da semana |  | X57 |
| contabilidade de crescimento | growth accounting | Dividir uma variação de usuários ativos ou de receita entre o que entrou de novo, o que cresceu e o que se perdeu. | contabilidade de crescimento, growth accounting |  | T13, X60 |

## Palavras da skill

Rótulos da tela do relatório definidos por esta skill. O texto não os explica; a dica e a lista de termos explicam.

| Termo preferido | Inglês | Definição | Buscar | Evitar | Princípios |
|---|---|---|---|---|---|
| veredito | verdict (go, conditional go, stop, hold) | A conclusão deste relatório: seguir, seguir com condições, parar ou aguardar. | veredito |  |  |
| grau de confiança | confidence grade | Quanto confiar em um número-chave. Confiança alta quer dizer que contagens e definições foram conferidas. Média quer dizer que um valor foi inferido ou que a definição não foi conferida. Baixa quer dizer que este valor deve ser questionado primeiro. | grau de confiança |  | T17 |
| certeza | likelihood wording (confirmed, suspected, possible) | Quanto o relatório tem certeza de uma armadilha de interpretação. Confirmado quer dizer conferido com os dados e o cálculo. Suspeito quer dizer que há sinais. Possível quer dizer que é só uma possibilidade. | certeza |  | T17 |
| inferência reversa | back-calculation | Uma contagem obtida de trás para frente a partir de uma taxa e do numerador (ou denominador). No relatório, aparece marcada com ≈. | inferido, inferida, inferidos, inferidas, inferência reversa, ≈ |  |  |
| premissa | assumption | Um valor definido para fazer um julgamento quando os dados não o traziam. No relatório, aparece marcado com "(premissa)". | (premissa) |  |  |
