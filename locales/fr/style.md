# Style of French reports

Read before writing a report in this language. The word lists the checker applies are in `strings.json` beside this file (`check`), the preferred terms in `glossary.md`.

- Loanwords: keep the English words French practitioners write as is: North Star Metric, holdout, ROAS, CAC paid and CAC blended, dark social, sample ratio mismatch (SRM). Everything else takes its French name (indicateur garde-fou, effet minimal détectable, intervalle de confiance, marge sur coûts variables).
- Base word: "indicateur" for metric, never "métrique" (indicateur levier, indicateur garde-fou, indicateur cible, arbre des indicateurs).
- Abbreviations: spell out once at first use in the report body, French name first, abbreviation in parentheses: chiffre d’affaires (CA), coût d’acquisition client (CAC), valeur vie client (LTV), effet minimal détectable (MDE), modèle de mix marketing (MMM). Then use only the short form.
- Marketing terms follow Google Ads and GA4 French help: entonnoir de conversion (not tunnel), taux de conversion (not taux de transformation), site or trafic référent, ROAS (retour sur dépenses publicitaires).
- Statistics: intervalle de confiance (IC), valeur p (not p-value), khi-deux, puissance statistique, taille d’échantillon. Write "intervalle de confiance à 95 %" as one phrase so the checker reads 95 % as a constant.
- Numbers and units: decimal comma, narrow space as thousands separator, non-breaking space before %, :, and "pt" for percentage points. "granularité" for the time grain, never "maille".
- Register: neutral, impersonal "on" and the infinitive for actions; no "afin de", no "au niveau de".
- Most often wrong: tunnel vs entonnoir, maille vs granularité, taux de coût vs taux de coût d’achat, marge de contribution vs marge sur coûts variables, p-value vs valeur p.
