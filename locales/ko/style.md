# Style of Korean reports

Read before writing a report in this language. The word lists the checker applies are in `strings.json` beside this file (`check`), the preferred terms in `glossary.md`.

- Register: 해요체 in reports. Glossary definitions are one or two 해요체 sentences.
- Abbreviations stay in Latin capitals (SRM, MDE, CVR, ROAS, CAC, LTV, WAU, MMM, YoY, WoW, MoM). Spell each out once in the first sentence that uses it: Korean first when the Korean name is standard ("표본 비율 불일치(SRM)", "최소 검출 효과(MDE)"), acronym first otherwise ("CAC(고객 획득 비용)", "ROAS(광고비 대비 매출)"). Headings, KPI labels and table cells may use the short form.
- Loanwords settled in Korean are written in Hangul: 가드레일 지표, 홀드아웃, 드라이버 지표, 리텐션, 코호트, 퍼널, 유닛 이코노믹스. Do not mix in "guardrail", "holdout", "activation".
- AARRR stages: 획득, 활성화, 유지, 매출, 추천, also in metric tags and funnel notes.
- Most often wrong: attribution is 기여 분석 (기여 ROAS, 기여 매출), never 귀속; practical significance is 실질적 유의성 기준, never 실용 경계; sample ratio mismatch is 표본 비율 불일치.
- Keep the dashboard's own metric name (Sign-up CVR) and use only that name inside the report, not a second one like 가입률.
- Particles follow standard Korean spacing: a particle attaches to the Latin word, number, symbol or code before it with no space (`SRM으로`, `2예요`, `13.6%가`, `` `fill.py`가 ``). `scripts/check` warns on a space before a particle in Korean reports. Units: %p for percentage points; 군당 for "per variant".

## Habitual phrasing to fix

Patterns that creep into Korean reports. The checker counts them (`check.patterns`).

| Pattern | Before | After | Source |
|---|---|---|---|
| '-적' suffix | "구조적인 문제가 있어요" | "가입 단계에 문제가 있어요" | W36 |
| Stacked '-의' | "가입자의 7일 재방문의 비율" | "가입자 7일 재방문율" | W57 |
| '것이다' ending | "확인이 필요한 것이에요" | "확인해야 해요" | W36 |
| '-들' plural | "모든 사용자들의 기록들" | "모든 사용자의 기록" | W59 |
| '~에 대해' | "전환율에 대해 분석했어요" | "전환율을 봤어요" | W61 |
| '~를 통해' | "실험을 통해 확인했어요" | "실험으로 확인했어요" | W61 |
| '~에 있어서' | "판정에 있어서 중요한 것은" | "판정에서 중요한 것은" | W61, W45 |
| Double passive | "효과가 있는 것으로 보여져요" | "효과가 있어 보여요" | W60 |
| '~에 의해' | "로그가 개발팀에 의해 수정됐어요" | "개발팀이 로그를 고쳤어요" | W32, W45 |
| '-하게 되었다' | "광고를 중단하게 됐어요" | "광고를 멈췄어요" | W36 |
