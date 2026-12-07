# Glossaire

La source des termes utilisés dans les rapports en français. `scripts/fill.py` lit ce tableau. Il entoure la première occurrence d’un mot de « Rechercher » dans chaque section d’une infobulle soulignée en pointillé qui affiche la définition, et la macro `{{glossary}}` liste les termes présents dans le texte.
`scripts/check` avertit quand un mot de « Éviter » apparaît dans le texte, et quand un rapport emploie à la fois le terme préféré et un mot de « Éviter » (deux noms pour une même notion).

- Terme préféré : le seul nom employé dans le rapport, le glossaire, les graphiques et les libellés fixes. Anglais : le nom anglais d’origine.
- Rechercher : les formes telles qu’elles apparaissent dans le texte, séparées par des virgules. La casse compte et la forme la plus longue l’emporte.
- Éviter : autres noms que l’on rencontre pour la même notion (synonymes, calques de l’anglais, mots vagues), à remplacer par le terme préféré. Jamais un mot de « Rechercher ». Vide s’il n’y en a pas.
- Anglicismes : on garde les termes que les praticiens français emploient tels quels (North Star Metric, holdout, ROAS, CAC paid et blended, dark social). Les autres notions prennent leur nom français. Une abréviation est développée une fois à sa première occurrence dans le rapport, par exemple « effet minimal détectable (MDE) ».
- Principes : identifiants dans `references/knowledge/`.
- Les mots de la skill sont des libellés propres à cette skill. Le texte ne les explique pas : l’infobulle et la liste des termes s’en chargent.

## Indicateurs et structure

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| North Star Metric | North Star Metric | L’indicateur unique sur lequel l’équipe s’aligne. Il reflète à la fois la valeur reçue par le client et le résultat de l’entreprise. | North Star Metric, North Star | Northstar | T06 |
| indicateur levier | driver metric, input metric | Un indicateur que l’équipe fait bouger directement pour faire monter la North Star Metric ou un indicateur cible. | indicateur levier, indicateurs leviers | métrique levier, input metric, driver metric | T07, D07 |
| indicateur cible | goal metric | L’indicateur sur lequel la décision est jugée. Dans une expérience, il est fixé avant le début. | indicateur cible, indicateurs cibles | métrique cible, métrique de succès | D07, X30 |
| indicateur garde-fou | guardrail metric | Un indicateur qui ne doit pas se dégrader pendant que l’indicateur cible monte. S’il se dégrade, le rapport le signale indépendamment du verdict. | indicateur garde-fou, indicateurs garde-fous, garde-fou, garde-fous | métrique garde-fou, guardrail metric | D07 |
| OMTM | One Metric That Matters | L’indicateur unique qui sert au verdict au stade actuel de l’entreprise. | OMTM, One Metric That Matters |  | D14 |
| arbre des indicateurs | metric tree | Un arbre qui décompose un grand indicateur en produits et en sommes. Il sert à trouver quelle branche a bougé. | arbre des indicateurs | arbre de KPI, arbre de métriques, arbre d’indicateurs | T08 |
| entonnoir de conversion | funnel | Les étapes de la visite à l’inscription, à l’activation et à l’achat, avec la part d’utilisateurs qui reste à chaque étape. | entonnoir de conversion, entonnoirs de conversion, entonnoir, Entonnoir | tunnel de conversion, tunnel d’achat, funnel | D25 |
| AARRR | acquisition, activation, retention, revenue, referral | Un cadre qui range les indicateurs d’un produit en cinq étapes : acquisition, activation, rétention, revenu et recommandation. | AARRR | métriques pirates | D11 |
| activation | activation | L’état où un inscrit vit pour la première fois la valeur centrale du produit. L’équipe définit ce qui compte comme activation. | activation |  | V07 |
| taux de conversion | conversion rate | Parmi les utilisateurs entrés dans une étape, la part qui passe à l’étape suivante. | taux de conversion, CVR | ratio de conversion, taux de transformation | D25 |
| canal d’acquisition | acquisition channel (paid, owned, referral, direct) | Le chemin par lequel l’utilisateur est arrivé. Paid désigne la publicité et owned les canaux propres. Referral désigne les autres sites et les liens partagés, direct le trafic sans source connue. | canal d’acquisition, canaux d’acquisition, canal d'acquisition, canaux d'acquisition, trafic payant, trafic direct, trafic référent | trafic referral | M18 |
| dark social | dark social | Les visites venues de messageries et d’e-mails, sans source enregistrée, et comptées en direct. | dark social |  | M18 |
| HEART | Happiness, Engagement, Adoption, Retention, Task success | Un cadre pour choisir les indicateurs d’expérience utilisateur dans l’ordre objectifs, signaux, indicateurs. | HEART |  | T15, D10 |

## Activité et rétention

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| WAU | weekly active users | Le nombre d’utilisateurs actifs au moins une fois dans la semaine. Précisez ce qui compte comme activité. | WAU, utilisateurs actifs hebdomadaires |  | T13 |
| DAU/MAU | DAU/MAU ratio | La part moyenne des utilisateurs actifs du mois qui viennent un jour donné. Ce ratio mesure la fréquence des visites. | DAU/MAU | stickiness | T14 |
| L28 | L28 (days active in last 28 days) | La répartition du nombre de jours d’activité sur les 28 derniers jours. Elle montre mieux les utilisateurs fréquents que le seul DAU/MAU. | L28, L7 |  | T14 |
| nouveaux, retenus, réactivés | new, retained, resurrected | Les utilisateurs actifs répartis entre ceux venus pour la première fois sur la période, ceux déjà venus sur la période précédente et ceux revenus après une pause. | nouveaux utilisateurs, utilisateurs réactivés, réactivés |  | T13 |
| quick ratio | quick ratio | (nouveaux + réactivés) / perdus. Au-dessus de 1, il entre plus d’utilisateurs qu’il n’en part. | quick ratio |  | T13 |
| cohorte | cohort | Un groupe d’utilisateurs arrivés sur la même période. La rétention se suit cohorte par cohorte. | cohorte, cohortes |  | D20, V09 |
| rétention J7 | D7 retention | La part des utilisateurs revenus le 7e jour (ou dans les 7 jours) après leur arrivée. Précisez s’il s’agit du jour N, d’un retour à tout moment après ce jour, ou d’une plage. | J7, J1, J30, D7, D1, D30 |  | T12 |
| courbe de rétention | retention curve | La ligne qui relie la rétention d’une cohorte jour après jour. Si elle se stabilise au lieu de tomber à 0, des utilisateurs restent. | courbe de rétention, courbes de rétention |  | T10 |
| PMF | product-market fit | L’état où le produit répond à un besoin du marché, si bien que les utilisateurs restent et se multiplient d’eux-mêmes. | PMF, product-market fit | adéquation produit-marché | T10, T11 |
| effet de mix | mix shift | Le taux global bouge parce que le poids des groupes change, alors que le taux de chaque groupe reste le même. | effet de mix, effet mix | mix shift, effet de structure | X43, M08 |

## Statistiques et expériences

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| intervalle de confiance | confidence interval | Si l’on mesurait de la même façon de nombreuses fois, 95 % de ces intervalles contiendraient la vraie valeur. Tous les intervalles de ce rapport sont des intervalles de confiance à 95 %. | intervalle de confiance, intervalles de confiance, IC | marge d’erreur | X10 |
| intervalle de Wilson | Wilson score interval | Un intervalle de confiance pour un taux. Il ne descend jamais sous 0, même avec un petit échantillon ou un taux proche de 0. | Wilson |  | T02 |
| intervalle de Newcombe | Newcombe interval | Un intervalle de confiance pour l’écart entre deux taux. On juge selon qu’il contient 0 ou non, pas selon que les deux intervalles se chevauchent. | Newcombe, intervalle de l’écart | intervalle de la différence | T03 |
| règle de trois statistique | rule of three | Une façon d’estimer la borne supérieure à 95 % par 3/n quand on observe 0 cas. | règle de trois statistique, rule of three |  | T01 |
| SRM | sample ratio mismatch | La taille des groupes d’une expérience s’écarte de la répartition prévue. En cas de SRM, on n’interprète pas les autres indicateurs comme des effets. | SRM, sample ratio mismatch | déséquilibre d’échantillonnage | X04 |
| MDE | minimum detectable effect | Le plus petit écart que l’échantillon et la puissance choisis permettent de détecter. Un écart plus petit veut dire « non vu », pas « absent ». | MDE, effet minimal détectable | effet minimum détectable, plus petit effet détectable | T05 |
| seuil de pertinence pratique | practical significance threshold | L’écart que l’équipe a fixé pour changer une décision. Si l’équipe n’en a pas fixé, la valeur est une hypothèse et porte la mention « (hypothèse) ». | seuil de pertinence pratique, seuil de pertinence | significativité pratique | T05 |
| puissance statistique | statistical power | La probabilité qu’une expérience détecte un écart quand il existe. On la fixe en général à 80 %. | puissance statistique | puissance du test | X17, X21 |
| taille d’échantillon | sample size | Le nombre de personnes nécessaires dans chaque groupe d’une expérience. Il découle du taux de base et du MDE. | taille d’échantillon, tailles d’échantillon, taille d'échantillon, taille de l’échantillon |  | T04, X19 |
| seuil | threshold | Un nombre fixé à l’avance. Si la valeur le franchit, la décision change. | seuil, seuils |  | D16 |

## Coûts et chiffre d’affaires

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| CAC | customer acquisition cost | La dépense publicitaire par nouveau client. Le CAC paid divise par les seuls clients venus de la publicité, le CAC blended par tous les nouveaux clients. | CAC, coût d’acquisition client, coût d'acquisition client |  | M11, M15 |
| délai de récupération du CAC | CAC payback period | Le nombre de mois nécessaires pour que la marge sur coûts variables d’un client rembourse son CAC. | délai de récupération du CAC, délai de récupération | payback, période de retour | M14 |
| ROAS | return on ad spend | Le chiffre d’affaires divisé par la dépense publicitaire. Calculé avec le chiffre d’affaires attribué par l’outil publicitaire, il inclut des ventes qui auraient eu lieu sans publicité. | ROAS, retour sur dépenses publicitaires | ROI publicitaire | M20 |
| attribution | attribution | Le fait d’imputer une conversion à une publicité ou à un canal. Les conversions attribuées ne sont pas des conversions incrémentales et sont en général plus nombreuses. | attribution, attribuées, attribués |  | M34 |
| incrémentalité | incrementality, lift | Le surplus par rapport à l’absence de publicité ou de changement. On le mesure avec un holdout ou une expérience. Le chiffre d’affaires incrémental divisé par la dépense publicitaire donne le ROAS incrémental (iROAS). | incrémentalité, incrémental, incrémentale, incrémentaux, incrémentales, iROAS |  | M30 |
| holdout | holdout group | Un groupe d’utilisateurs volontairement exclu d’une publicité ou d’un changement. Il sert de référence pour mesurer l’incrémentalité. | groupe holdout, holdout, holdouts | groupe témoin | M30, M32 |
| MMM | marketing mix modeling | Un modèle qui estime la contribution de chaque canal à partir des séries de dépenses publicitaires et de chiffre d’affaires par canal. On le calibre avec des tests d’incrémentalité. | MMM, modèle de mix marketing, modélisation du mix marketing | marketing mix modeling | M38, M40 |
| LTV | customer lifetime value | L’argent qu’un client rapporte sur toute la durée de la relation. On la calcule sur la marge sur coûts variables, pas sur le chiffre d’affaires. | LTV, valeur vie client | CLV, CLTV | V48 |
| marge sur coûts variables | contribution margin | Le chiffre d’affaires moins les coûts variables de chaque vente, comme le coût des produits, les commissions et la livraison. | marge sur coûts variables | marge de contribution | S47 |

## Périodes

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| glissement annuel | YoY, year over year | La variation par rapport à la même période un an plus tôt. Pour un indicateur saisonnier, on juge sur cette base plutôt que sur la période précédente. | glissement annuel, YoY |  | X58 |
| variation sur la période précédente | DoD, WoW, MoM, QoQ | La variation par rapport au jour, à la semaine, au mois ou au trimestre précédent. Vérifiez que la durée et la répartition des jours de semaine sont les mêmes. | WoW, MoM, QoQ, période précédente |  | D35, X45 |
| moyenne mobile | moving average | La ligne des moyennes des derniers jours, décalée d’un jour à chaque point. Une moyenne mobile sur 7 jours efface l’effet du jour de la semaine. | moyenne mobile, moyennes mobiles |  | X59 |
| saisonnalité | seasonality | Les hausses et baisses qui reviennent chaque année, chaque mois ou chaque jour de la semaine. L’indice du jour de semaine est la moyenne de ce jour divisée par la moyenne globale. | saisonnalité, indice du jour de semaine, coefficient saisonnier |  | X57 |
| comptabilité de la croissance | growth accounting | La décomposition d’une variation des utilisateurs actifs ou du chiffre d’affaires en ce qui est nouveau, ce qui a augmenté et ce qui a été perdu. | comptabilité de la croissance | growth accounting | T13, X60 |

## Mots de la skill

Libellés de l’écran du rapport définis par cette skill. Le texte ne les explique pas : l’infobulle et la liste des termes s’en chargent.

| Terme préféré | Anglais | Définition | Rechercher | Éviter | Principes |
|---|---|---|---|---|---|
| verdict | verdict (go, conditional go, stop, hold) | La conclusion de ce rapport : go, go sous conditions, stop ou en attente. | verdict |  |  |
| fiabilité | confidence grade | Le degré de confiance à accorder à un chiffre clé. Élevée : effectifs et définition vérifiés. Moyenne : valeur reconstituée ou définition non vérifiée. Faible : valeur à mettre en doute en premier. | fiabilité, Fiabilité |  | T17 |
| certitude | likelihood wording (confirmed, suspected, possible) | Le degré de certitude sur un piège d’interprétation. Confirmé : vérifié avec les données et le calcul. Suspecté : il y a des indices. Possible : ce n’est qu’une possibilité. | certitude |  | T17 |
| reconstitution | back-calculation | Un effectif retrouvé à rebours à partir d’un taux et de son numérateur (ou dénominateur). Il est signalé par ≈. | reconstitué, reconstituée, reconstitués, reconstitution, ≈ |  |  |
| hypothèse | assumption | Une valeur fixée pour pouvoir juger alors qu’elle ne figurait pas dans les données. Elle est signalée par « (hypothèse) ». | (hypothèse) |  |  |
