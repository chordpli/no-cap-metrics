# Glossar

Die Quelle der Begriffe in deutschen Berichten. `scripts/fill.py` liest diese Tabelle. Es versieht das erste Vorkommen eines „Suchen“-Worts pro Abschnitt mit einem gepunktet unterstrichenen Tooltip, der die Definition zeigt, und das Makro `{{glossary}}` listet die Begriffe, die im Text vorkommen.
`scripts/check` warnt, wenn ein „Vermeiden“-Wort im Text steht, und wenn ein Bericht den bevorzugten Begriff und ein „Vermeiden“-Wort zugleich nutzt (zwei Namen für einen Begriff).

- Bevorzugter Begriff: der einzige Name im Bericht, im Glossar, in Diagrammen und festen Beschriftungen. Englisch: der englische Ausgangsname.
- Suchen: kommagetrennte Formen, wie sie im Berichtstext vorkommen. Groß- und Kleinschreibung zählt, die längste Form gewinnt.
- Vermeiden: andere Namen, die für denselben Begriff kursieren (Synonyme, Lehnübersetzungen, vage Wörter). Sie werden durch den bevorzugten Begriff ersetzt. Nie ein Wort aus „Suchen“. Leer, wenn es keine gibt.
- Anglizismen: Begriffe aus Experimenten und Online-Marketing bleiben englisch, wo deutsche Praktiker sie so schreiben (Holdout, Guardrail, Funnel, Conversion-Rate, Retention, ROAS, MDE, SRM), als Bindestrich-Komposita mit deutschem Grundwort. Das Grundwort für „metric“ ist immer „Kennzahl“, nicht „Metrik“. Klassische Statistik und Rechnungswesen bleiben deutsch (Konfidenzintervall, Teststärke, Stichprobengröße, Deckungsbeitrag). Eine Abkürzung wird beim ersten Vorkommen im Bericht einmal ausgeschrieben, etwa „Minimum Detectable Effect (MDE)“.
- Prinzipien: IDs in `references/knowledge/`.
- Begriffe des Skills sind Bezeichnungen, die dieser Skill festlegt. Der Text erklärt sie nicht, das übernehmen Tooltip und Begriffsliste.

## Kennzahlen und Struktur

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| North Star Metric | North Star Metric | Die eine Kennzahl, auf die sich das Team ausrichtet. Sie bildet den Nutzen für Kunden und das Geschäftsergebnis zugleich ab. | North Star Metric, North Star | Northstar | T06 |
| Treiberkennzahl | driver metric, input metric | Eine Kennzahl, die das Team direkt bewegt, um die North Star Metric oder eine Zielkennzahl zu steigern. | Treiberkennzahl, Treiberkennzahlen | Driver-Metrik, Input-Metrik, Input-Kennzahl | T07, D07 |
| Zielkennzahl | goal metric | Die Kennzahl, an der die Entscheidung gemessen wird. In einem Experiment wird sie vor dem Start festgelegt. | Zielkennzahl, Zielkennzahlen | Erfolgskennzahl, Primärmetrik | D07, X30 |
| Guardrail-Kennzahl | guardrail metric | Eine Kennzahl, die sich nicht verschlechtern darf, während die Zielkennzahl steigt. Verschlechtert sie sich, warnt der Bericht getrennt vom Urteil. | Guardrail-Kennzahl, Guardrail-Kennzahlen, Guardrail | Guardrail-Metrik, Schutzkennzahl | D07 |
| OMTM | One Metric That Matters | Die eine Kennzahl, die in der aktuellen Geschäftsphase für das Urteil zählt. | OMTM, One Metric That Matters |  | D14 |
| Kennzahlenbaum | metric tree | Ein Baum, der eine große Kennzahl in Produkte und Summen zerlegt. Damit findet man den Ast, der sich bewegt hat. | Kennzahlenbaum | KPI-Baum, Metrikbaum, Metric Tree | T08 |
| Funnel | funnel | Die Schritte vom Besuch über Registrierung und Aktivierung bis zum Kauf und der Anteil, der in jedem Schritt übrig bleibt. | Funnel, Funnels, Conversion-Funnel | Verkaufstrichter, Conversion-Trichter | D25 |
| AARRR | acquisition, activation, retention, revenue, referral | Ein Rahmen, der Produktkennzahlen in fünf Stufen teilt: Akquise, Aktivierung, Retention, Umsatz und Empfehlung. | AARRR | Piraten-Metriken | D11 |
| Aktivierung | activation | Der Zustand, in dem ein registrierter Nutzer den Kernnutzen des Produkts zum ersten Mal erlebt. Was als Aktivierung zählt, legt das Team fest. | Aktivierung | Activation | V07 |
| Conversion-Rate | conversion rate | Von allen Nutzern, die eine Stufe erreichen, der Anteil, der in die nächste Stufe übergeht. | Conversion-Rate, Conversion-Raten, CVR | Konversionsrate, Conversion Rate, Umwandlungsrate | D25 |
| Akquisitionskanal | acquisition channel (paid, owned, referral, direct) | Der Weg, auf dem ein Nutzer kam. Paid ist Werbung, Owned sind eigene Kanäle. Referral sind andere Websites und geteilte Links, Direct ist Traffic ohne bekannte Quelle. | Akquisitionskanal, Akquisitionskanäle, Akquisitionskanälen, Paid, Referral, Direct |  | M18 |
| Dark Social | dark social | Besuche über Links, die per Messenger-App oder E-Mail geteilt werden. Sie hinterlassen keine Quelle und werden als Direct gezählt. | Dark Social |  | M18 |
| HEART | Happiness, Engagement, Adoption, Retention, Task success | Ein Rahmen, um Kennzahlen zur Nutzererfahrung in der Reihenfolge Ziele, Signale, Kennzahlen auszuwählen. | HEART |  | T15, D10 |

## Aktivität und Retention

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| WAU | weekly active users | Die Zahl der Nutzer, die in einer Woche mindestens einmal aktiv waren. Geben Sie an, was als Aktivität zählt. | WAU, wöchentlich aktive Nutzer |  | T13 |
| DAU/MAU | DAU/MAU ratio | Der durchschnittliche Anteil der monatlich aktiven Nutzer, die an einem Tag kommen. Er zeigt die Besuchshäufigkeit. | DAU/MAU | Stickiness | T14 |
| L28 | L28 (days active in last 28 days) | Die Verteilung, an wie vielen der letzten 28 Tage ein Nutzer aktiv war. Sie zeigt häufige Nutzer besser als DAU/MAU allein. | L28, L7 |  | T14 |
| neu, gehalten, reaktiviert | new, retained, resurrected | Aktive Nutzer, aufgeteilt in solche, die in diesem Zeitraum zum ersten Mal kamen, solche, die auch im vorigen Zeitraum kamen, und solche, die nach einer Pause zurückkamen. | neue Nutzer, reaktivierte Nutzer, Reaktivierung | wiederbelebte Nutzer | T13 |
| Quick Ratio | quick ratio | (neu + reaktiviert) / abgewandert. Über 1 kommen mehr Nutzer hinzu, als gehen. | Quick Ratio |  | T13 |
| Kohorte | cohort | Eine Gruppe von Nutzern, die im selben Zeitraum gekommen sind. Retention wird Kohorte für Kohorte verfolgt. | Kohorte, Kohorten |  | D20, V09 |
| D7-Retention | D7 retention | Der Anteil der Nutzer, die am 7. Tag (oder innerhalb von 7 Tagen) nach dem Start wiederkamen. Geben Sie an, ob Tag N, jederzeit danach oder ein Zeitfenster gemeint ist. | D7-Retention, D7, D1, D30 | Tag-7-Bindung | T12 |
| Retention-Kurve | retention curve | Die Linie, die die Retention einer Kohorte Tag für Tag verbindet. Flacht sie ab, statt auf 0 zu fallen, bleiben Nutzer dauerhaft. | Retention-Kurve, Retention-Kurven, Retentionskurve, Retentionskurven |  | T10 |
| PMF | product-market fit | Der Zustand, in dem das Produkt einen Marktbedarf erfüllt, sodass Nutzer von selbst bleiben und mehr werden. | PMF, Product-Market-Fit | Product-Market Fit, Markt-Produkt-Passung | T10, T11 |
| Mix-Effekt | mix shift | Die Gesamtrate bewegt sich, weil sich die Zusammensetzung der Gruppen ändert, während die Rate jeder Gruppe gleich bleibt. | Mix-Effekt, Mix-Effekts | Mixeffekt, Mix Shift, Struktureffekt | X43, M08 |

## Statistik und Experimente

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| Konfidenzintervall | confidence interval | Würde man oft auf dieselbe Weise messen, enthielten 95 % dieser Bereiche den wahren Wert. Alle Intervalle in diesem Bericht sind 95-%-Konfidenzintervalle. | Konfidenzintervall, Konfidenzintervalle, Konfidenzintervalls, Konfidenzintervallen, KI | Vertrauensintervall, Fehlerbereich | X10 |
| Wilson-Intervall | Wilson score interval | Ein Konfidenzintervall für eine Rate. Es fällt nie unter 0, auch bei kleiner Stichprobe oder einer Rate nahe 0. | Wilson-Intervall, Wilson |  | T02 |
| Newcombe-Intervall | Newcombe interval | Ein Konfidenzintervall für die Differenz zweier Raten. Man urteilt danach, ob es 0 enthält, nicht danach, ob sich die beiden Einzelintervalle überschneiden. | Newcombe-Intervall, Newcombe, Differenzintervall |  | T03 |
| Dreierregel | rule of three | Eine Faustregel, die bei 0 Fällen die obere 95-%-Grenze mit 3/n schätzt. | Dreierregel | Rule of Three | T01 |
| SRM | sample ratio mismatch | Die Gruppengrößen eines Experiments weichen von der geplanten Aufteilung ab. Bei einem SRM werden andere Kennzahlen nicht als Effekt interpretiert. | SRM, Sample Ratio Mismatch | Stichprobenungleichgewicht | X04 |
| MDE | minimum detectable effect | Der kleinste Unterschied, den die gewählte Stichprobe und Teststärke erkennen können. Ein kleinerer Unterschied heißt „nicht gesehen“, nicht „nicht vorhanden“. | MDE, Minimum Detectable Effect | minimaler nachweisbarer Effekt, kleinster messbarer Effekt | T05 |
| Schwelle praktischer Relevanz | practical significance threshold | Der Unterschied, ab dem das Team eine Entscheidung ändert. Hat das Team keinen festgelegt, ist der Wert eine Annahme und trägt den Vermerk „(Annahme)“. | Schwelle praktischer Relevanz, praktische Relevanz, praktischer Relevanz | praktische Signifikanz | T05 |
| Teststärke | statistical power | Die Wahrscheinlichkeit, dass ein Experiment einen vorhandenen Unterschied erkennt. Meist auf 80 % festgelegt. | Teststärke | statistische Power, Trennschärfe | X17, X21 |
| Stichprobengröße | sample size | Die Zahl der Personen, die jede Experimentgruppe braucht. Sie ergibt sich aus der Basisrate und dem MDE. | Stichprobengröße, Stichprobengrößen, pro Gruppe |  | T04, X19 |
| Schwelle | threshold | Eine vorab festgelegte Zahl. Überschreitet oder unterschreitet der Wert sie, ändert sich die Entscheidung. | Schwelle, Schwellen, Schwellenwert, Schwellenwerte |  | D16 |

## Kosten und Umsatz

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| CAC | customer acquisition cost | Die Werbeausgaben pro Neukunde. Paid CAC teilt nur durch die Kunden aus Werbung, Blended CAC durch alle Neukunden. | CAC, Kundenakquisitionskosten | Kundengewinnungskosten | M11, M15 |
| CAC-Amortisationsdauer | CAC payback period | Die Zahl der Monate, bis der Deckungsbeitrag eines Kunden seinen CAC wieder eingespielt hat. | CAC-Amortisationsdauer, Amortisationsdauer | Payback-Periode, CAC-Payback | M14 |
| ROAS | return on ad spend | Umsatz geteilt durch Werbeausgaben. Rechnet man mit dem vom Werbetool zugeordneten Umsatz, enthält er Umsatz, der auch ohne Werbung entstanden wäre. | ROAS, Return on Ad Spend | Werbe-ROI, Werbeertrag | M20 |
| Attribution | attribution | Die Zuordnung einer Conversion zu einer Anzeige oder einem Kanal. Attribuierte Conversions sind keine inkrementellen und meist mehr. | Attribution, attribuiert, attribuierte, attribuierten |  | M34 |
| Inkrementalität | incrementality, lift | Das, was im Vergleich zu keiner Werbung oder keiner Änderung zusätzlich entsteht. Gemessen mit einem Holdout oder einem Experiment. Inkrementeller Umsatz geteilt durch Werbeausgaben ergibt den inkrementellen ROAS (iROAS). | Inkrementalität, inkrementell, inkrementelle, inkrementellen, inkrementeller, iROAS |  | M30 |
| Holdout | holdout group | Eine Nutzergruppe, die bewusst von Werbung oder einer Änderung ausgenommen wird. Sie ist die Basis, um Inkrementalität zu messen. | Holdout-Gruppe, Holdout-Gruppen, Holdout, Holdouts | Ausschlussgruppe | M30, M32 |
| MMM | marketing mix modeling | Ein Modell, das den Beitrag jedes Kanals aus Zeitreihen von Werbeausgaben und Umsatz je Kanal schätzt. Es wird mit Ergebnissen von Inkrementalitätstests kalibriert. | MMM, Marketing-Mix-Modell, Marketing-Mix-Modellierung | Marketing Mix Modeling | M38, M40 |
| LTV | customer lifetime value | Das Geld, das ein Kunde über die gesamte Beziehung einbringt. Berechnet aus dem Deckungsbeitrag, nicht aus dem Umsatz. | LTV, Customer Lifetime Value | CLV, Kundenlebenswert | V48 |
| Deckungsbeitrag | contribution margin | Umsatz minus die variablen Kosten jedes Verkaufs, etwa Warenkosten, Gebühren und Versand. | Deckungsbeitrag, Deckungsbeiträge, Deckungsbeitrags | Contribution Margin, Kontributionsmarge | S47 |

## Zeiträume

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| Vorjahresvergleich | YoY, year over year | Die Veränderung gegenüber demselben Zeitraum ein Jahr zuvor. Bei saisonalen Kennzahlen urteilt man danach statt nach dem Vorzeitraum. | Vorjahresvergleich, YoY |  | X58 |
| Vorperiodenvergleich | DoD, WoW, MoM, QoQ | Die Veränderung gegenüber dem vorigen Tag, der vorigen Woche, dem vorigen Monat oder Quartal. Prüfen Sie, ob Länge und Wochentagsverteilung gleich sind. | Vorperiodenvergleich, WoW, MoM, QoQ |  | D35, X45 |
| gleitender Durchschnitt | moving average | Die Linie aus dem Durchschnitt der letzten Tage, Tag für Tag weitergeschoben. Ein gleitender 7-Tage-Durchschnitt entfernt den Wochentagseffekt. | gleitender Durchschnitt, gleitenden Durchschnitt, gleitende Durchschnitt, gleitenden Durchschnitts |  | X59 |
| Saisonalität | seasonality | Auf und Ab, das sich jedes Jahr, jeden Monat oder jeden Wochentag wiederholt. Der Wochentagsindex ist der Wochentagsdurchschnitt geteilt durch den Gesamtdurchschnitt. | Saisonalität, Wochentagsindex, saisonbereinigt |  | X57 |
| Growth Accounting | growth accounting | Die Aufteilung einer Veränderung aktiver Nutzer oder des Umsatzes in Neuzugänge, Wachstum und Verluste. | Growth Accounting | Wachstumsbuchhaltung | T13, X60 |

## Begriffe des Skills

Bezeichnungen auf dem Berichtsbildschirm, die dieser Skill festlegt. Der Text erklärt sie nicht, das übernehmen Tooltip und Begriffsliste.

| Bevorzugter Begriff | Englisch | Definition | Suchen | Vermeiden | Prinzipien |
|---|---|---|---|---|---|
| Urteil | verdict (go, conditional go, stop, hold) | Das Ergebnis dieses Berichts: Go, Go mit Bedingungen, Stopp oder Abwarten. | Urteil |  |  |
| Verlässlichkeit | confidence grade | Wie sehr man einer Kernzahl trauen kann. Hoch: Fallzahlen und Definition geprüft. Mittel: zurückgerechnet oder Definition nicht geprüft. Niedrig: zuerst anzweifeln. | Verlässlichkeit |  | T17 |
| Gewissheit | likelihood wording (confirmed, suspected, possible) | Wie sicher der Bericht bei einer Deutungsfalle ist. Bestätigt: mit Daten und Rechnung geprüft. Vermutet: Es gibt Anzeichen. Möglich: nur eine Möglichkeit. | Gewissheit |  | T17 |
| Rückrechnung | back-calculation | Eine Fallzahl, die aus einer Rate und ihrem Zähler (oder Nenner) rückwärts ermittelt wurde. Im Bericht wird sie mit ≈ markiert. | zurückgerechnet, zurückgerechnete, zurückgerechneten, Rückrechnung, ≈ |  |  |
| Annahme | assumption | Ein Wert, der für ein Urteil festgelegt wurde, weil er nicht in den Daten stand. Im Bericht wird er mit „(Annahme)“ markiert. | (Annahme) |  |  |
