# no-cap-metrics

[English](../README.md) | **한국어**

**지표만 가져오세요. 결정을 들고 가세요.** no cap은 영어 슬랭으로 "뻥 없이, 진짜로"라는 뜻이에요. 숫자는 모두 다시 계산하고, 비율마다 분모를 붙이고, 바로 실행할 판정 하나를 내요.

지표 자료(대시보드 캡처, CSV, SQL 결과, OKR 현황)를 받아 숫자를 다시 계산하고, 판정과 다음 행동을 담은 **HTML 보고서 한 장**을 만드는 Claude Code 스킬이에요.

독자는 대부분 첫 화면만 보고 닫아요. 그래서 첫 화면에 판정, 핵심 숫자 3개, 추천 문장을 두고 계산, 정의, 근거는 아래 절이나 접힌 칸으로 내려요.

![보고서 첫 화면: 판정 띠, 구간과 신뢰도가 붙은 핵심 숫자 카드 셋, 추천 문장과 다음 행동 다섯이 든 결정 칸](images/ko/first-screen.png)

보고서는 사용자의 언어로 써요. 고정 문구, 숫자와 날짜와 통화 형식, 글 검사가 그 언어를 따라요(`locales/<code>/`).

보고서 예시(합성 데이터). 같은 자료와 분석을 언어마다 옮겼어요.

| 보고서 | 보여 주는 것 | 한국어 | English | Français | Deutsch | 日本語 | Português |
|---|---|---|---|---|---|---|---|
| 온라인 쇼핑몰 1년 치 일 자료 | 기간 탭, 같은 기간 대비, 기기 구성 변화, 홀드아웃으로 잰 증분 ROAS, 관점 다섯과 직무 아홉 | [ko](../examples/2026-12-05-sample-commerce-year.ko.html) | [en](../examples/2026-12-05-sample-commerce-year.en.html) | [fr](../examples/2026-12-05-sample-commerce-year.fr.html) | [de](../examples/2026-12-05-sample-commerce-year.de.html) | [ja](../examples/2026-12-05-sample-commerce-year.ja.html) | [pt-BR](../examples/2026-12-05-sample-commerce-year.pt-BR.html) |
| 결제 화면 A/B 실험 | SRM이라 판단 보류, 나빠진 가드레일 지표 | [ko](../examples/2026-12-04-sample-checkout-ab.ko.html) | [en](../examples/2026-12-04-sample-checkout-ab.en.html) | | | | |
| 주간 OKR 리뷰 | 광고 코호트 0/40의 상한, 급등한 Sign-up CVR, 신규가 끌어올린 WAU, [독립 검토](../examples/2026-12-04-sample-weekly-okr.en.review.md) | [ko](../examples/2026-12-04-sample-weekly-okr.ko.html) | [en](../examples/2026-12-04-sample-weekly-okr.en.html) | | | | |

## 30초 시작

```bash
npx skills add chordpli/no-cap-metrics -g -a claude-code
```

Claude Code 플러그인으로도 설치할 수 있어요.

```text
/plugin install no-cap-metrics --marketplace chordpli/no-cap-metrics
```

직접 clone해도 돼요.

```bash
git clone https://github.com/chordpli/no-cap-metrics.git ~/.claude/skills/no-cap-metrics
```

`-g`는 사용자 범위 설치라 모든 프로젝트에서 쓸 수 있어요. 빼면 지금 프로젝트에만 설치돼요. 설치한 뒤 Claude Code를 다시 켜요.

그다음 자료를 붙여 평소 말로 부탁해요. 자료를 붙이지 않아도 돼요.
스킬은 먼저 손 닿는 자료를 찾아요. 폴더 안의 파일, 연결된 도구(분석 도구, 데이터 웨어하우스, 시트, 광고 플랫폼, 이슈 트래커 같은 MCP 서버), 로그인된 명령줄 도구를 봐요. 어떤 결정에 쓸지, 기간, 가져올 출처를 한 번에 물은 뒤 읽기만 하는 방식으로 집계해 가져오고, 가져온 내역을 데이터 표에 남겨요.

```text
이 지표 분석해 줘
```

이런 말에도 같은 스킬이 불려요.

```text
A/B 테스트 결과 봐 줘
이 CSV로 주간 지표 정리해 줘
전환율이 올랐는데 좋아진 거 맞아?
광고 늘려도 될까?
리텐션 코호트 표 해석해 줘
review this A/B test
```

`/no-cap-metrics`로 바로 부를 수도 있어요. 보고서는 지정한 언어로 쓰고, 따로 말하지 않으면 요청한 문장의 언어로 써요. 한국어 보고서는 해요체예요.

### 언어

지원 언어는 한국어(ko), 영어(en), 프랑스어(fr), 독일어(de), 일본어(ja), 브라질 포르투갈어(pt-BR)예요. 그 밖의 언어는 고정 문구를 영어로 두고 `<html lang>`과 본문은 그 언어로 써요.
언어를 고른 근거는 두 가지예요.
- AI 사용 비율: [Microsoft AI Diffusion Report 2026 Q1](https://www.microsoft.com/en-us/research/wp-content/uploads/2026/05/Microsoft-AI-Diffusion-Report-2026-Q1.pdf)에서 프랑스(47.8%), 벨기에, 스위스, 캐나다가 15위 안, 오스트리아와 독일이 25위 안이라 프랑스어와 독일어를 넣었어요. [Anthropic AI Usage Index](https://www.anthropic.com/research/how-australia-uses-claude) 1인당 순위에도 룩셈부르크와 스위스가 상위예요.
- Claude 전체 사용량: [Anthropic Economic Index 2025년 9월](https://www.anthropic.com/research/anthropic-economic-index-september-2025-report)에서 미국, 인도 다음으로 브라질이 3.7%, 일본은 보고서 차트 기준 상위권이라 브라질 포르투갈어와 일본어를 넣었어요.
언어를 더하려면 `locales/en/`을 `locales/<code>/`로 복사해 `strings.json`과 `glossary.md`를 번역해요.

## 무엇을 하나요

### 첫 화면에서 판정이 끝나요

- **판정 한 줄**과 배지(진행, 조건부, 멈춤, 판단 보류)
- **핵심 숫자 3개.** 카드마다 값, 변화, 표본, 신뢰도 낱말이 있어요. 색만으로 전하지 않아요.
- **결정 칸.** 추천 한 문장, 근거 셋까지, 결정을 바꾸는 기준선, 담당과 기한과 완료 기준이 붙은 다음 행동 다섯까지
- 1440x900 창에서 판정, 카드 셋, 추천 문장이 810px 안에 들어와요.

### 숫자는 옮기지 않고 다시 계산해요

- 비율마다 분자와 분모, 지표마다 95% 신뢰구간(비율은 윌슨 구간)을 붙여요.
- 0건은 3의 법칙 상한으로 적어요. "141명 중 0명"이 "0%"로 읽히지 않게 해요.
- A/B 실험은 SRM, 차이 구간, 실질적 유의성 기준, 가드레일 지표 순으로 읽어요.
- 전후 비교는 비율 변화를 구성 효과와 비율 효과로 가르고, 원인은 확정하지 못한다고 적어요.
- `scripts/check`가 비율을 분자와 분모로 다시 계산해 어긋나면 막아요.

### 기간 단위

일 자료면 가장 작은 단위를 찾아 주, 월, 분기, 연으로 다시 묶어요. 차트마다 단위 탭이 붙고, 같은 요일과 같은 날 수끼리 견주고, 진행 중인 기간은 빼고, 작년 같은 기간을 겹쳐 그려요.

![차트의 기간 탭: 일, 주, 월, 분기, 연 가운데 월을 고른 화면, 진행 중인 달은 빠져 있어요](images/ko/period-tabs.png)

### 관점 다섯과 직무 아홉

지표를 다섯 관점(획득과 비용, 경험과 행동, 사업과 전략, 실험과 신뢰, 나누는 기준)으로 봐요. 본 관점과 빠진 관점, 빠진 관점에 필요한 자료를 보고서에 적어요.

읽는 사람은 직무로 거를 수 있어요. 칩(경영진, 마케팅, 프로덕트 기획, 전략기획, 그리고 "다른 직무 5" 안의 다섯)을 누르면 그 직무가 읽는 블록만 남아요. 판정, 핵심 숫자, 결정, 신뢰 경고는 늘 보여요. 상태 줄이 고른 직무와 숨긴 블록 수를 늘 알려 주고, 주소(`#roles=marketing,pm`)에 선택이 남고, 숨은 블록으로 가는 링크를 누르면 그 블록이 펼쳐져요.

![붙어 다니는 막대의 직무 칩: 마케팅과 프로덕트 기획을 고르고 다른 직무를 펼친 화면, 상태 줄이 숨긴 블록 수를 알려요](images/ko/role-chips.png)

### 팀 누구나 읽을 수 있어요

- 업계 표준 용어를 쓰고, 절마다 처음 한 번 점선 밑줄 툴팁을 달고, 끝에 접힌 용어 목록(50개쯤)을 둬요.
- 주장마다 원칙을 번호로 인용해요. 원칙 409개가 출처와 함께 들어 있어요. 출처는 논문, 공식 문서, 공개 글이고 항목마다 URL이나 DOI를 붙였어요. 책은 쓰지 않아요.
- 밝은 화면과 다크 모드, 390px 휴대폰 폭, 인쇄를 지원해요.

![같은 첫 화면의 다크 모드](images/ko/first-screen-dark.png)

<img src="images/ko/mobile-390.png" alt="390px 폭의 첫 화면" width="300">

## 필요한 것

- Claude Code
- Python 3. 스크립트는 표준 라이브러리만 써요.
- 선택: 브라우저 도구(예: Playwright). 보고서를 열어 화면을 확인해요. 방법은 `references/visual.md` 9절이에요.

## 쓰는 법

스킬이 알아서 돌려요. 직접 돌릴 때는 이렇게 해요.

```bash
python3 -I scripts/stats.py ratio 0 141                  # 비율, 신뢰구간, 0건 상한
python3 -I scripts/stats.py diff 244 3050 408 2400        # 두 비율의 차이와 차이 구간
python3 -I scripts/stats.py srm 5000 5200 --ratio 1:1     # A/B 집단 크기 점검
python3 -I scripts/fill.py --skeleton --lang ko > report.ko.src.html   # 한국어 고정 문구가 든 본문 뼈대
python3 -I scripts/fill.py report.ko.src.html --out report.ko.html     # 이름의 .ko.가 언어를 정해요
python3 -I scripts/check report.ko.html --strict
```

절차와 규칙은 `SKILL.md`가 원본이에요(영어). `examples/`에는 위 보고서가 언어별 본문 조각(`.<code>.src.html`), 완성본(`.<code>.html`), 언어와 무관한 자료 표(`.data.md`)와 함께 있어요.

## 스크립트

| 파일 | 하는 일 |
|---|---|
| `scripts/review.py` | 독립 검토: 두 번째 분석가에게 넘길 결론과 데이터 꾸러미, 모든 지적이 처리됐는지 확인 |
| `scripts/ledger.py` | 모든 프로젝트의 결정 장부(OS 데이터 폴더. Windows `%APPDATA%`, macOS `~/Library/Application Support`, Linux `~/.local/share`): 프로젝트별 지난 판정과 기준선과 결과, 다시 볼 때가 된 결정, 프로젝트별 A/B 성공률 |
| `scripts/stats.py` | 비율, 구간, 차이, 역산, 기준선 건수, 표본 크기, MDE, 거짓 양성 위험, SRM, 평균, 구성 변화, 기간 단위 묶기와 비교 |
| `scripts/periods.py` | `stats.py`, `charts.py`, `check`가 같이 쓰는 기간 계산. 가장 작은 단위를 찾아 다시 묶고 진행 중인 기간을 가려요 |
| `scripts/l10n.py` | `locales/<code>/`를 읽어 언어별 숫자, 날짜, 통화 형식을 맞추고 검사용으로 되읽어요 |
| `scripts/fill.py` | 본문 조각을 틀에 끼우고 매크로와 차트를 바꿔요 |
| `scripts/charts.py` | 차트 하나를 SVG로 찍어요 |
| `scripts/cite.py` | 지식 항목을 찾고 근거 표를 만들어요 |
| `scripts/check` | 완성 보고서를 검사해요 |
| `scripts/selftest.py` | 스크립트와 틀의 회귀 검사예요 |
| `scripts/verify_sources.py` | 지식 파일의 출처 형식을 검사해요 |

인자 없이 돌리면 도움말이 나오고 종료 코드는 2예요.

## 개인정보

스킬은 내 컴퓨터에서만 돌아요. 서버가 없고, 아무것도 모으지 않고, 어디로도 보내지 않아요.

- 건네받은 파일과 캡처를 읽고, HTML 보고서 한 장과 작업 파일을 디스크에 써요.
- 파이썬 스크립트는 `urllib`, `requests`, `socket`, `http.client`를 쓰지 않고 네트워크에 접속하지 않아요. 외부 프로그램도 부르지 않아요.
- `scripts/ledger.py`의 결정 장부(판정, 기준선, 결과)는 OS 사용자 데이터 폴더에 저장돼요. Windows는 `%APPDATA%`, macOS는 `~/Library/Application Support`, Linux는 `~/.local/share`예요. 그 폴더 밖으로 나가지 않고, 폴더를 지우면 모든 프로젝트 기록이 지워져요.
- 보고서는 외부 글꼴, 스크립트, CDN이 없는 한 파일이에요. 스크립트에 `fetch`, `XMLHttpRequest`, `WebSocket` 같은 호출이 있으면 `scripts/check`가 막아요.
- 스킬 규칙은 회사 이름, 서비스 이름, 수치를 웹 검색에 넣지 말고, 개인을 알아볼 수 있는 행은 보고서에 옮기지 말라고 해요.

## 라이선스

[MIT](../LICENSE)
