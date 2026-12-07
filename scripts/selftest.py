#!/usr/bin/env python3
"""Checks that scripts/check catches what it must. Breaks the example reports on purpose, runs the checker and expects the failure.
The calculation and chart scripts run on inputs with known values; their output and exit code are checked.
Language cases check number formats per language, the localized skeleton and banned words per language.

Usage: python3 -I scripts/selftest.py   (exit code 1 if any case is missed)
"""
import os
import re
import subprocess
import sys
import json
import shutil
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GOOD = os.path.join(ROOT, "examples", "2026-12-04-sample-weekly-okr.ko.html")
AB = os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.ko.html")
YEAR = os.path.join(ROOT, "examples", "2026-12-05-sample-commerce-year.ko.html")


def sub(pattern, repl, count=1):
    return lambda t: re.sub(pattern, repl, t, count=count, flags=re.S)


# The example reports are Korean, so the strings swapped in below are Korean sample text.
CASES = [
    ("term tooltip with an empty definition", sub(r'(<span class="term"[^>]*?)data-def="[^"]*"', r'\g<1>data-def=""'), "empty definition (data-def)"),
    ("term tooltip not reachable by keyboard", sub(r'(<span class="term") tabindex="0"', r"\g<1>"), "tabindex"),
    ("rate differs from numerator/denominator", sub(r'(data-k="408" data-n="2400">)17\.0%', r"\g<1>18.0%"), "the shown value"),
    ("rate without n", sub(r'(<p class="verdict-why">)', r"\g<1>전환율이 42% 로 올랐어요. "), "a rate without n"),
    ("rate whose denominator is not visible", sub(r'<p class="kpi-n">가입 408명/방문 기기 2,400대', '<p class="kpi-n">기기 기준'), "the denominator 2400"),
    ("change differs from before and after", sub(r'(data-from="430" data-to="520">)\+20\.9%', r"\g<1>+30.9%"), "the shown change"),
    ("interval differs from the recomputed one", sub(r'(data-dci="244/3050>408/2400"[^>]*>)\+7\.2', r"\g<1>+6.2"), "the shown interval"),
    ("em dash", sub(r'(<p class="verdict-why">)', "\\g<1>재사용이 막혔어요 — 광고는 그대로예요. "), "em dash"),
    ("ellipsis", sub(r'(<p class="verdict-why">)', "\\g<1>아직 모르겠어요… "), "ellipsis"),
    ("arrow", sub(r'(<p class="verdict-why">)', "\\g<1>방문 → 가입 순서예요. "), "arrow"),
    ("banned word (ko)", sub(r'(<p class="verdict-why">)', r"\g<1>매우 낮아요. "), "banned word '매우'"),
    ("formal Korean ending", sub(r'(<p class="verdict-why">)', r"\g<1>재사용이 없습니다. "), "formal ending"),
    ("six reasons", sub(r'(<ul class="reco-why">)', r"\g<1><li>가</li><li>나</li><li>다</li>"), "at most 3 reasons"),
    ("two key number cards", sub(r'<article class="kpi">.*?</article>', ""), "3 key number cards"),
    ("no verdict", sub(r'<section id="verdict".*?</section>', ""), "verdict"),
    ("two recommendations", sub(r'(<p class="reco-line">.*?</p>)', r'\g<1><p class="reco-line">둘째 추천이에요.</p>'), "exactly one recommendation"),
    ("six next actions", sub(r'(<div class="panel next">.*?<ol>)', r'\g<1>' + '<li><span class="what">더 할 일이에요</span> 담당 기한</li>' * 3), "1 to 5"),
    ("outside stylesheet", sub(r"</head>", '<link rel="stylesheet" href="https://example.com/a.css"></head>'), "outside file"),
    ("outside script", sub(r"</head>", '<script src="https://example.com/a.js"></script></head>'), "outside file"),
    ("outside image", sub(r"<footer>", '<img alt="" src="https://example.com/a.png"><footer>'), "outside file"),
    ("fetch call", sub(r"window\.__reportCheck=", "fetch('/x');window.__reportCheck="), "network"),
    ("macro placeholder left", sub(r"<footer>", "<footer>{{이 보고서가 다루지 못한 것}} "), "placeholder"),
    ("skeleton placeholder left", sub(r"<footer>", "<footer>[[이 보고서가 다루지 못한 것]] "), "placeholder"),
    ("unknown item ID", sub(r'id="src-T01"', 'id="src-Z99"'), "not an item ID in the knowledge files"),
    ("status without a word", sub(r'(<p class="badge" data-status="bad">)하한선 아래', r"\g<1>"), "status has no word"),
    ("unknown status value", sub(r'(<p class="badge" )data-status="hold"', r'\g<1>data-status="maybe"'), "not a valid value"),
    ("confidence word mismatch", sub(r'(<p class="kpi-conf" )data-level="mid"', r'\g<1>data-level="low"'), "confidence word does not match"),
    ("chart without a table", sub(r'<details class="table-view">.*?</details>', ""), "table or legend"),
    ("no dark mode", sub(r"prefers-color-scheme", "prefers-xx"), "dark mode"),
    ("broken internal link", sub(r'href="#t-wau"', 'href="#t-none"'), "link target does not exist"),
    ("trap without certainty", sub(r'<span class="certainty">확인</span>', '<span class="certainty">아마</span>'), "give each trap a certainty"),
    ("no decision supported", sub(r"<dt>도울 결정</dt><dd>.*?</dd>", ""), "decision this report supports"),
    ("empty decision supported", sub(r"(<dt>도울 결정</dt><dd>).*?(</dd>)", r"\g<1>\g<2>"), "decision this report supports"),
    ("numerator above denominator", sub(r'data-k="408" data-n="2400">17\.0%', 'data-k="2400" data-n="408">588.2%'), "between 0 and the denominator"),
    ("unnamed figure", sub(r'(<div class="bars-body" role="img") aria-label="[^"]*"', r"\g<1>"), "has no aria-label"),
    ("text set below 12px", sub(r'<p class="verdict-why">', '<p class="verdict-why" style="font-size:10px">'), "smaller than 12px"),
    ("template text size reduced", sub(r"\.c-val\{font-weight:650\}", ".c-val{font-weight:650;font-size:10.5px}"), "smaller than 12px"),
    ("no spacing tokens", sub(r"--space-4:16px;", ""), "spacing tokens"),
    ("reference labels overlap", sub(r'style="left:66\.67%" data-ref="target">목표', 'style="left:40.00%" data-ref="target">목표'), "labels overlap"),
    ("SVG text that shrinks with width", sub(r'(<section id="funnel"[^>]*>)', r'\g<1><svg viewBox="0 0 100 20"><text x="0" y="10">가</text></svg>'), "holds <text>"),
]

# Caught as warnings. Run with --strict to see exit code 1 and the warning text
LONG = "앞 코호트와 견준 값이고 분모는 대시보드 숫자에서 거꾸로 계산했으며 정의는 아직 확인하지 못했고 다음 주에 다시 볼 값이라서 지금은 판단에 쓰지 않아요. "


def all_approx(t):
    """Marks every calculation of the confirmed card (t-zero) as back-calculated."""
    return re.sub(r'(<article class="trap" id="t-zero"[^>]*>.*?</article>)',
                  lambda m: m.group(1).replace('data-k=', 'data-approx="kn" data-k=').replace('data-ref="ci"', 'data-ref="ci" data-approx="n"'),
                  t, count=1, flags=re.S)


WARNS = [
    ("first screen overflows", sub(r'(<p class="kpi-delta">)', r"\g<1>" + LONG * 6), "the recommendation is cut off"),
    ("key number line wraps", sub(r'(<p class="kpi-delta">)', r"\g<1>" + LONG * 6), "will likely wrap"),
    ("chart card title is a label", sub(r"<h3>광고 가입자는 아무도[^<]*</h3>", "<h3>D7 리텐션</h3>"), "is a label"),
    ("guess sentence in a confirmed card", sub(r'<span class="certainty">추측</span>', '<span class="certainty">확인</span>'), "a confirmed card holds a"),
    ("confirmed card on back-calculated numbers only", all_approx, "every calculation in a confirmed card rests on back-calculated"),
    ("conditions do not state back-calculation", lambda t: re.sub(r'(<section id="conditions".*?</section>)', lambda m: m.group(1).replace("역산", "계산"), t, count=1, flags=re.S), "but the conditions do not say"),
    ("conditions do not state the rule of three", lambda t: re.sub(r'(<section id="conditions".*?</section>)', lambda m: m.group(1).replace("3의 법칙", "어림 규칙"), t, count=1, flags=re.S), "but the conditions do not say so"),
    ("back-calculated big number with high confidence", sub(r'(<p class="kpi-value"><span[^>]*data-k="290" data-n="520")(>.*?<p class="kpi-conf" )data-level="mid"(.*?)신뢰도 중간',
                                                           r'\g<1> data-approx="k"\g<2>data-level="high"\g<3>신뢰도 높음'), "Back-calculated values go up to mid only"),
    ("long main text sentence", sub(r'(<p class="takeaway">)', r"\g<1>" + LONG), "a main text sentence has"),
    ("two glosses on one line", sub(r'(<p class="verdict-why">)', r"\g<1>코호트(같은 주 가입 묶음)와 퍼널(단계별 남는 비율)을 봐요. "), "2 glosses in parentheses"),
    ("degree adverb", sub(r'(<p class="verdict-why">)', r"\g<1>아주 낮아요. "), "degree adverb"),
    ("translationese habit", sub(r'(<p class="verdict-why">)', r"\g<1>광고에 대해 다시 봐요. "), "habit pattern"),
    ("word to avoid", sub(r'(<p class="verdict-why">)', r"\g<1>해적 지표로 보면 그래요. "), "use the term 'AARRR'"),
    ("long direct quote", sub(r'(<p class="metric-read">)', r"\g<1><q>가입한 사람의 대부분이 첫날 하루만 쓰고 다시 돌아오지 않는다는 것이 이번 분기의 가장 큰 문제였다</q> "), "a direct quote of"),
    ("particle cut off after a parenthesis", lambda t: re.sub(r"([)%](?:</[a-z]+>)*)⁠", r"\1", t, count=1), "can fall to the next line"),
    ("only two interpretation traps", sub(r'<article class="trap" id="t-(?:wau|season)"[^>]*>.*?</article>', "", count=2), "3 or more interpretation traps"),
    ("no gaps section", sub(r'<section id="gaps".*?</section>', ""), "a gaps and next experiments section (#gaps)"),
    ("rate trend drawn as bars", sub(r'class="chart bars line-ci"', 'class="chart bars"'), "a rate trend is drawn as bars"),
    ("no views table", sub(r'<table class="views">', "<table>"), "five views table"),
    ("one view row removed", sub(r'<tr data-view="business">.*?</tr>', ""), "'business and strategy'"),
    ("uncovered view with nothing needed", sub(r'(<tr data-view="business">.*?<td>없음</td><td>).*?(?=</td>)', r"\g<1>"), "nor what is needed to see it"),
    ("no time grain in the conditions", sub(r"<dt>기간 단위</dt><dd>.*?</dd>", ""), "the time grain in the conditions"),
    ("difference and interval decimals differ", sub(r'(data-from="8" data-to="17"[^>]*>)\+9\.0%p', r"\g<1>+9.00%p", count=0), "different decimal places"),
]


# Against the previous version (the example as is), catches a version with supporting text removed. Runs with --against
WARNS += [
    ("term not wrapped in a tooltip", sub(r'<span class="term"[^>]*>([^<]*)</span>', r"\g<1>"), "not wrapped in a tooltip"),
]

sys.path.insert(0, HERE)
from fill import fold_glossary, tag_roles, wrap_terms  # noqa: E402
import l10n  # noqa: E402

BODY = "<html><body>{}</body></html>"
TERMS = [
    ("longer term wrapped first", BODY.format('<section id="a"><p>차이 구간이 0 보다 커요</p></section>'), 'data-term="뉴컴 구간"'),
    ("only the first use per section", BODY.format('<section id="a"><p>SRM 이에요. SRM 이면</p></section><section id="b"><p>SRM 을 봐요</p></section>'), 2),
    ("number macros and charts skipped", BODY.format('<section id="a"><span class="ratio" data-k="1" data-n="2">SRM</span><svg><text>SRM</text></svg></section>'), 0),
    ("sources section and links skipped", BODY.format('<section id="sources"><p>SRM</p></section><section id="c"><a href="#x">SRM</a></section>'), 0),
    ("joined words and verb forms skipped", BODY.format('<section id="a"><p>XSRM 이고 판정해요</p></section>'), 0),
    ("term with a particle wrapped", BODY.format('<section id="a"><p>코호트별로 봐요</p></section>'), 1),
]

MAIN = '<html><body><header class="top"></header><nav class="jump"></nav><main>{}</main></body></html>'
ROLE_TAGS = [
    ("roles from title words", MAIN.format('<section id="metrics" class="block"><div class="card"><h3>소셜광고 CAC 가 올랐어요</h3></div></section>'), 'data-roles="marketing,finance"'),
    ("trust group always shown", MAIN.format('<section id="metrics" class="block"><div class="group" data-view="trust"><div class="card"><h3>배정 비율</h3></div></div></section>'), 'data-roles="all"'),
    ("explicit roles win", MAIN.format('<section id="metrics" class="block"><div class="card" data-roles="cs"><h3>CAC</h3></div></section>'), 'data-roles="cs"><h3>'),
    ("top bar row holds role chips", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '</header>\n<div class="bar" id="bar">\n<div class="bar-row bar-roles">\n  <div class="scroller"><div class="roles"'),
    ("status line between the two rows", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), 'aria-live="polite"></p>\n<div class="bar-row bar-jump">\n  <div class="scroller"><nav class="jump"'),
    ("jump links keep their names", MAIN.replace('<nav class="jump"></nav>', '<nav class="jump"><a href="#gaps">빈 곳과 다음 실험</a></nav>').format('<section id="gaps" class="block"><div class="card"><h3>빈 곳</h3></div></section>'), '<a href="#gaps">빈 곳과 다음 실험</a>'),
    ("block count per chip", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), 'data-role="pm" aria-pressed="false"'),
    ("chip without blocks is dimmed", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), 'class="role-chip none" data-role="exec"'),
    ("chips after the main four fold", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '>다른 직무 5</button>'),
    ("status line is aria-live", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '<p class="role-status" id="role-status" aria-live="polite"></p>'),
]

AGAINST = [
    ("funnel section of the previous version removed", sub(r'<section id="funnel".*?</section>', ""), "went missing"),
    ("one trap removed", sub(r'<article class="trap" id="t-wau"[^>]*>.*?</article>', ""), "interpretation units"),
]


# Breaks the commerce year example to see view, period and role checks
YEAR_CASES = [
    ("broken view link", sub(r'href="#g-biz"', 'href="#g-none"'), "is not in the report"),
    ("unknown view name", sub(r'data-view="trust" id="g-trust"', 'data-view="money" id="g-trust"'), "unknown view"),
    ("tab with data disabled", sub(r'(data-unit="year" aria-controls="p-rev-year" aria-selected="false" tabindex="-1")>', r"\g<1> disabled>"), "is disabled, which does not match"),
    ("default grain panel hidden", sub(r'(<div class="period-panel" id="p-rev-month"[^>]*data-unit="month")>', r"\g<1> hidden>"), "the panel shown at first"),
    ("wrong period chart comparison", sub(r'(<p class="period-read">[^\n]*?MoM: .*?data-from="544259600" data-to="665186400"[^>]*>)\+22\.2%', r"\g<1>+12.2%"), "the shown change"),
]


def drop_role(role):
    """Removes one role from data-roles. An empty value becomes all"""
    def f(t):
        def one(m):
            rs = [r for r in m.group(1).split(",") if r != role]
            return f'data-roles="{",".join(rs) or "all"}"'
        return re.sub(r'data-roles="([^"]*)"', one, t)
    return f


YEAR_WARNS = [
    ("role chip with no blocks to show", drop_role("cs"), "picking the 'cs' chip"),
    ("block matching no role", sub(r'(<article class="metric" id="m-cac")[^>]*?data-roles="[^"]*"', r"\g<1>"), "a block matches no role"),
]
YEAR_CASES += [
    ("unknown role name", sub(r'(<article class="metric" id="m-cac"[^>]*?data-roles=")[^"]*"', r'\g<1>sales"'), "unknown role"),
]


# Breaks the variant comparison (A/B) example to see the minimum content warnings per data type
AB_WARNS = [
    ("A/B without a funnel section", lambda t: re.sub(r'<a href="#funnel">퍼널</a>', "", re.sub(r'<section id="funnel".*?</section>', "", t, count=1, flags=re.S)), "a funnel section (per variant"),
    ("A/B without an SRM test", lambda t: t.replace("카이제곱", "검정 값"), "an SRM test"),
    ("A/B without a re-test sample size", lambda t: t.replace("군당 표본", "필요한 수"), "a re-test sample size"),
]


DAILY = os.path.join(ROOT, "examples", "2026-12-05-sample-commerce-year.data", "daily.csv")
SEVENTY = '{"label":"Visits","unit":"users","points":[' + ",".join(
    '{"d":"2026-%02d-%02d","v":%d}' % (((1, 1 + i) if i < 31 else (2, i - 30) if i < 59 else (3, i - 58)) + (100 + i,)) for i in range(70)) + "]}"
DELTA_MARGIN = '{"label":"Difference","rows":[{"name":"CVR","a":[484,10100],"b":[551,10850]}],"lines":[{"label":"Practical margin","value":0.5,"assumed":true}]}'
# Chart and stats cases run in the default language (English)
TOOLS = [
    ("rate trend with a confidence band", ["charts.py", "line_ci", '{"label":"CVR","unit":"%","points":[{"x":"W1","k":40,"n":1000},{"x":"W2","k":52,"n":1000}]}'], 0, 'class="c-band"'),
    ("same period last year overlaid", ["charts.py", "yoy_overlay", '{"label":"Revenue","unit":"k USD","points":[{"x":"Nov","value":66519,"prev":62953}]}'], 0, 'class="c-line prev"'),
    ("two points in time as a dumbbell", ["charts.py", "dumbbell", '{"label":"Checkout completion","a_label":"Before","b_label":"After","rows":[{"name":"Mobile","a":[5130,9089],"b":[4543,9248]}],"decimals":2}'], 0, "−7.32 pp"),
    ("mix change as a slope", ["charts.py", "slope", '{"label":"Device share","a_label":"Oct","b_label":"Nov","parts":[{"name":"Mobile","a":157784,"b":156002},{"name":"PC","a":67626,"b":94429}]}'], 0, 'data-k="94429" data-n="250431"'),
    ("rate panels of a period chart are lines", ["charts.py", "periods", '{"label":"CVR","unit":"%","default":"week","points":[' + ",".join('{"d":"2026-01-%02d","k":%d,"n":1000}' % (i + 1, 40 + i % 5) for i in range(28)) + "]}"], 0, 'line-ci'),
    ("same period last year (YoY) with an interval", ["stats.py", "period", "--csv", DAILY, "--date", "date", "--k", "orders", "--n", "visitors", "--where", "device=mobile"], 0,
     "same period last year (YoY) Nov 2025 3.82% to Nov 2026 3.22%  (-0.59 pp"),
    ("month in progress compares the same days", ["stats.py", "period", "--csv", DAILY, "--date", "date", "--value", "revenue", "--unit", "KRW"], 0, "in progress: Dec 2026 (4/31 slots)"),
    ("period chart enables only grains with data", ["charts.py", "periods", SEVENTY], 0, 'data-units="day week month"'),
    ("period chart quarter tab disabled", ["charts.py", "periods", SEVENTY], 0, 'data-unit="quarter" aria-controls'),
    ("stats without arguments", ["stats.py"], 2, "Usage:"),
    ("fill without arguments", ["fill.py"], 2, "Usage:"),
    ("weekly inflow of one arm", ["stats.py", "size", "0.10", "0.12", "--weekly-per-arm", "2000"], 0, "duration        1.9 weeks"),
    ("SRM tolerance range", ["stats.py", "srm", "5238", "5237", "--tolerance"], 0, "5,070 ~ 5,405"),
    ("mean from a sum only", ["stats.py", "mean", "--sum", "1000", "--n", "10"], 0, "no interval"),
    ("comma in a large percent change", ["stats.py", "change", "1450", "21400"], 0, "+1,375.9%"),
    ("difference chart with a practical margin", ["charts.py", "delta", DELTA_MARGIN], 0, "Practical margin (assumed) ±0.5 pp"),
    ("close reference labels on two rows", ["charts.py", "delta", DELTA_MARGIN], 0, 'iv-scale" style="height:36px"'),
    ("distant reference labels on one row", ["charts.py", "interval", '{"label":"Reuse rate","rows":[{"name":"Cohort","k":7,"n":40,"unit":"users"}],"lines":[{"label":"Floor","value":10,"kind":"floor"},{"label":"Target","value":20,"kind":"target"}],"max":30}'], 0, '<div class="iv-scale"><span'),
    ("upper bound for zero events", ["stats.py", "ratio", "0", "141"], 0, "rule of three 2.13%"),
    ("interval of a difference of two rates", ["stats.py", "diff", "248", "2362", "318", "1546"], 0, "+10.07 pp"),
    ("threshold counts", ["stats.py", "threshold", "210", "0.10"], 0, "30 or more"),
    ("false positive risk from a given success rate", ["stats.py", "fpr", "--success-rate", "0.10"], 0, "false positive risk 22.0%"),
    ("false positive risk without a success rate is assumed", ["stats.py", "fpr"], 0, "26.4%  (Airbnb Search)"),
    ("false positive risk rejects a rate above 1", ["stats.py", "fpr", "--success-rate", "1.5"], 2, "between 0 and 1"),
    ("a significant difference points to fpr", ["stats.py", "diff", "248", "2362", "318", "1546"], 0, "also run `fpr`"),
    ("counts against a base group", ["stats.py", "threshold", "9000", "--vs", "480", "4000"], 0, "1,193 or more"),
    ("threshold without a base", ["stats.py", "threshold", "100"], 2, "give one of"),
    ("multiple comparison correction", ["stats.py", "diff", "161", "730", "198", "1100", "--comparisons", "6"], 0, "99.17% CI"),
    ("p adjusted for comparisons", ["stats.py", "diff", "161", "730", "198", "1100", "--comparisons", "6"], 0, "p adjusted for 6 comparisons = 0.1946"),
    ("rule with the base rate only", ["stats.py", "size", "0.02", "0.10"], 0, "base rate rule  49 per arm"),
    ("denominator of 0", ["stats.py", "diff", "5", "0", "3", "10"], 2, "the denominator must be 1 or more"),
    ("numerator above denominator", ["stats.py", "ratio", "5", "3"], 2, "the numerator between 0 and the denominator"),
    ("rate out of range", ["stats.py", "size", "0.136", "1.5"], 2, "between 0 and 1"),
    ("confidence level out of range", ["stats.py", "ratio", "5", "100", "--level", "1"], 2, "--level must be between 0 and 1"),
    ("threshold with a sample of 0", ["stats.py", "threshold", "0", "0.10"], 2, "the sample must be 1 or more"),
    ("threshold of 0", ["stats.py", "threshold", "210", "0"], 2, "between 0 and 1"),
    ("only one group", ["stats.py", "srm", "10"], 2, "two or more"),
    ("duplicate segment name", ["stats.py", "mix", "a:1/10,a:2/10", "a:3/10,a:4/10"], 2, "duplicate segment name"),
    ("sample size", ["stats.py", "size", "0.136", "0.16"], 0, "3,436"),
    ("group size mismatch", ["stats.py", "srm", "5000", "5200", "--ratio", "1:1"], 0, "p ="),
    ("Simpson's paradox", ["stats.py", "mix", "search:480/4000,referral:250/1000", "search:1170/9000,referral:270/1000"], 0, "Simpson's paradox"),
    ("share of the mix effect", ["stats.py", "mix", "ads:231/2178,other:17/184", "ads:300/1386,other:18/160"], 0, "mix effect share  1%"),
    ("bar value from numerator and denominator", ["charts.py", "bars", '{"unit":"%","points":[{"x":"Oct","k":730,"n":5000}]}'], 0, 'data-k="730" data-n="5000">14.6%'),
    ("bar without a value", ["charts.py", "bars", '{"unit":"users","points":[{"x":"Oct"}]}'], 2, "has no value"),
    ("chart spec missing a field", ["charts.py", "funnel", '{"label":"Funnel"}'], 2, "lacks a required field"),
    ("empty chart spec", ["charts.py", "funnel", '{"label":"Funnel","steps":[]}'], 2, "is empty"),
    ("chart spec that is not an object", ["charts.py", "bars", "[]"], 2, "must be a JSON object"),
    ("bar with a denominator of 0", ["charts.py", "bars", '{"unit":"%","points":[{"x":"Oct","k":0,"n":0}]}'], 2, "denominator n = 0"),
    ("bar with numerator above denominator", ["charts.py", "bars", '{"unit":"%","points":[{"x":"Oct","k":5,"n":3}]}'], 2, "numerator k <= denominator n"),
    ("interval chart with numerator above denominator", ["charts.py", "interval", '{"label":"Reuse rate","rows":[{"name":"Cohort","k":50,"n":40,"unit":"users"}]}'], 2, "numerator k <= denominator n"),
    ("difference chart with a denominator of 0", ["charts.py", "delta", '{"label":"Difference","rows":[{"name":"CVR","a":[1,0],"b":[2,10]}]}'], 2, "denominator n = 0"),
    ("bar with back-calculated numerator and denominator", ["charts.py", "bars", '{"unit":"%","points":[{"x":"W1","value":3.3,"k":16,"n":480,"approx":"kn"},{"x":"W2","k":90,"n":1546}]}'], 0, "(≈16/≈480)</span> numerator and denominator back-calculated"),
    ("bar with a back-calculated numerator only", ["charts.py", "bars", '{"unit":"%","points":[{"x":"W1","value":8.8,"k":5,"n":57,"approx":"k"},{"x":"W2","k":18,"n":318}]}'], 0, 'c-n">n=57<'),
    ("interval drawn from back-calculated numbers", ["charts.py", "interval", '{"label":"Reuse rate","rows":[{"name":"Earlier cohort","k":7,"n":40,"unit":"users","approx":"kn"}]}'], 0, "(≈7/≈40"),
    ("unknown back-calculation mark", ["charts.py", "bars", '{"unit":"%","points":[{"x":"W1","k":5,"n":57,"approx":"x"}]}'], 2, "approx is one of"),
    ("difference chart", ["charts.py", "delta", '{"label":"Difference","rows":[{"name":"CVR","a":[484,10100],"b":[551,10850]}],"decimals":2}'], 0, "+0.29 pp"),
    ("value label at a reference line goes above it", ["charts.py", "bars", '{"unit":"users","points":[{"x":"W1","value":41},{"x":"W2","value":145},{"x":"W3","value":214}],'
     '"lines":[{"label":"Floor","value":150,"kind":"floor"},{"label":"Target","value":700,"kind":"target"}]}'], 0, 'top:85.2px">41<'),
    ("many bars name only the first and last", ["charts.py", "bars", '{"unit":"%","points":[' + ",".join(
        '{"x":"%d/%d~%d","k":%d,"n":1200}' % (10 + i // 4, 1 + 7 * (i % 4), 7 + 7 * (i % 4), 120 + 6 * i) for i in range(8)) + "]}"], 0, 'class="c-x at-end">11/22~28<'),
]


# Language cases: number formats round trip through canon(), the skeleton is localized, banned words follow <html lang>
NUMBERS = {
    # lang: (pct(13.6), pp(1.2), span(12.0, 15.4, "%"), times(1.32), num(1234.5, 1))
    "en": ("13.6%", "+1.2 pp", "12.0–15.4%", "1.32×", "1,234.5"),
    "fr": ("13,6 %", "+1,2 pt", "12,0–15,4 %", "1,32×", "1 234,5"),
    "de": ("13,6 %", "+1,2 Pp.", "12,0–15,4 %", "1,32×", "1.234,5"),
    "ko": ("13.6%", "+1.2%p", "12.0~15.4%", "1.32배", "1,234.5"),
    "ja": ("13.6%", "+1.2ポイント", "12.0〜15.4%", "1.32倍", "1,234.5"),
    "pt-BR": ("13,6%", "+1,2\u00a0p.p.", "12,0–15,4%", "1,32×", "1.234,5"),
}
PLAIN = ("13.6%", "+1.2%p", "12.0~15.4%", "1.32x", "1234.5")
SKELETON = {"en": "Decision", "fr": "Décision", "de": "Entscheidung", "ko": "결정", "ja": "意思決定", "pt-BR": "Decisão"}
BANNED = {"en": "It is very low. ", "fr": "C'est vraiment bas. ", "ja": "非常に低い水準です。", "pt-BR": "Está realmente baixo. "}


def number_cases():
    out = []
    for code, shown in NUMBERS.items():
        l10n.use(code)
        made = (l10n.pct(13.6), l10n.pp(1.2), l10n.span(12.0, 15.4, "%"), l10n.times(1.32), l10n.num(1234.5, 1))
        back = tuple(l10n.canon(s) for s in made)
        back = back[:4] + (back[4].replace(",", ""),)
        ok = made == shown and back == PLAIN
        out.append((f"number format round trip ({code})", ok, "" if ok else f"made {made}, read back {back}"))
    l10n.use(l10n.DEFAULT)
    return out


def skeleton_cases():
    out = []
    for code, label in SKELETON.items():
        code_, text = tool(["fill.py", "--skeleton", "--lang", code])
        ok = code_ == 0 and label in text and "⟪" not in text and "⟫" not in text
        out.append((f"localized skeleton ({code})", ok, "" if ok else f"exit code {code_}, label '{label}' or leftover tokens"))
    return out


YEARS = {c: os.path.join(ROOT, "examples", f"2026-12-05-sample-commerce-year.{c}.html") for c in ("ko", "en", "fr", "de", "ja", "pt-BR")}


def cjk_cases(tmp):
    """Every language version of the one-year example passes, and Japanese sentences split on 。 for the length rule."""
    out = []
    for code, path in YEARS.items():
        rc, res = run(path, "--strict")
        out.append((f"one-year example passes ({code})", rc == 0, "" if rc == 0 else res.strip().splitlines()[-1]))
    ja = open(YEARS["ja"], encoding="utf-8").read()
    long_sentence = "測定値は" + "前の期間と同じ定義で集計しており" * 10 + "です。短い文です。"
    text = re.sub(r'(<p class="verdict-why">)', lambda m: m.group(1) + long_sentence, ja, count=1)
    path = os.path.join(tmp, "long.ja.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    rc, res = run(path, "--strict")
    ok = rc == 1 and "a sentence of" in res and "短い文です" not in res.split("a sentence of", 1)[1][:200]
    out.append(("Japanese sentence length splits on 。", ok, "" if ok else f"exit code {rc}"))
    return out


def term_cases(tmp):
    """One concept, one name: a report that uses the preferred term and an avoid word of the same row gets a warning, per language."""
    out = []
    for code, path in YEARS.items():
        l10n.use(code)
        row = next((g for g in l10n.glossary_rows() if g["avoid"] and len(g["term"]) > 1), None)
        if row is None:
            out.append((f"two names for one concept ({code})", False, "the glossary has no avoid words"))
            continue
        text = open(path, encoding="utf-8").read()
        text = re.sub(r'(<p class="verdict-why">)', lambda m: m.group(1) + f"{row['term']} / {row['avoid'][0]}. ", text, count=1)
        tmp_path = os.path.join(tmp, f"terms.{code}.html")
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(text)
        rc, res = run(tmp_path, "--strict")
        ok = rc == 1 and "two names for one concept" in res
        out.append((f"two names for one concept ({code})", ok, "" if ok else f"exit code {rc}"))
    l10n.use(l10n.DEFAULT)
    return out


def locale_cases():
    """Every locale defines every key of the English locale, so no fixed text falls back to English by accident."""
    import json
    root = os.path.join(ROOT, "locales")
    en = json.load(open(os.path.join(root, "en", "strings.json"), encoding="utf-8"))
    out = []
    for code in sorted(os.listdir(root)):
        path = os.path.join(root, code, "strings.json")
        if code == "en" or not os.path.isfile(path):
            continue
        L = json.load(open(path, encoding="utf-8"))
        miss = [f"{k}.{kk}" for k, v in en.items() if isinstance(v, dict) for kk in v if kk not in L.get(k, {})]
        miss += [k for k, v in en.items() if not isinstance(v, dict) and k not in L and k != "font"]
        out.append((f"locale has every key ({code})", not miss, ", ".join(miss[:5])))
    return out


def guardrail_cases(tmp):
    """The A/B makeup check finds the guardrail card by the guardrail word of the report language."""
    out = []
    for code, path in YEARS.items():
        l10n.use(code)
        words = l10n.load()["check"].get("guardrail") or ["guardrail"]
        text = open(AB if code == "ko" else path, encoding="utf-8").read()
        ok = any(w.lower() in text.lower() for w in words)
        out.append((f"guardrail word present in the {code} example", ok, "" if ok else f"none of {words}"))
    ab = open(AB, encoding="utf-8").read()
    stripped = re.sub(r'(<p class="metric-tag">[^<]*?)(가드레일|guardrail)', r"\1", ab, flags=re.I)
    p = os.path.join(tmp, "noguard.ko.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(stripped)
    rc, res = run(p, "--strict")
    ok = "guardrail metric cards" in res
    out.append(("A/B without a guardrail tag is flagged (ko)", ok, "" if ok else f"exit code {rc}"))
    l10n.use(l10n.DEFAULT)
    return out


def particle_cases(tmp):
    """Korean reports attach particles (SRM으로, 2예요); a spaced particle is flagged, an attached one is not, and other languages are not checked."""
    out = []
    ko = open(YEARS["ko"], encoding="utf-8").read()
    for name, line, expect in (("spaced particle is flagged (ko)", "SRM 으로 봤어요. ", True),
                               ("attached particle passes (ko)", "SRM으로 봤어요. ", False)):
        text = re.sub(r'(<p class="verdict-why">)', lambda m: m.group(1) + line, ko, count=1)
        path = os.path.join(tmp, f"particle-{expect}.ko.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        rc, res = run(path, "--strict")
        hit = "space before a Korean particle" in res
        out.append((name, hit == expect, "" if hit == expect else f"exit code {rc}"))
    return out


def doc_cases():
    """The skill's own documents use the preferred terms of their language and standard Korean particle spacing."""
    code, text = tool(["lint_docs.py"])
    return [("documents use preferred terms (lint_docs.py)", code == 0, "" if code == 0 else text.strip().splitlines()[0])]


def banned_cases(good, tmp):
    out = []
    for code, line in BANNED.items():
        word = next(w for w in l10n.load(code)["check"]["banned"] if w.lower() in line.lower())
        text = re.sub(r'<html lang="[^"]*"', f'<html lang="{code}"', good, count=1)
        text = re.sub(r'(<p class="verdict-why">)', lambda m: m.group(1) + line, text, count=1)
        path = os.path.join(tmp, f"banned.{code}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        rc, res = run(path)
        expect = f"banned word '{word}'"
        ok = rc == 1 and expect in res
        out.append((f"banned word ({code})", ok, "" if ok else f"exit code {rc}, expected '{expect}'"))
    return out


def ja_adverb_cases(tmp):
    """Japanese runs words together, so a degree adverb inside a sentence must still be counted."""
    src = os.path.join(ROOT, "examples", "2026-12-05-sample-commerce-year.ja.html")
    text = open(src, encoding="utf-8").read()
    i = text.index('<p class="takeaway">') + len('<p class="takeaway">')
    path = os.path.join(tmp, "ja-adverb.ja.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text[:i] + "売上はとても大きく伸びました。" + text[i:])
    code, out = run(path, "--strict")
    return [("a Japanese degree adverb inside a sentence is counted", "degree adverb 'とても'" in out, out[-300:])]


def ledger_cases(tmp):
    """Decision ledger: one home for every project, named by git remote or a remembered folder."""
    import shutil
    h = os.path.join(tmp, "mdr-home")
    repo = os.path.join(tmp, "shop")
    plain = os.path.join(tmp, "memo", "reports")
    os.makedirs(os.path.join(repo, ".git"), exist_ok=True)
    os.makedirs(os.path.join(repo, "reports"), exist_ok=True)
    os.makedirs(plain, exist_ok=True)
    with open(os.path.join(repo, ".git", "config"), "w", encoding="utf-8") as f:
        f.write('[core]\n\tbare = false\n[remote "origin"]\n\turl = git@github.com:acme/shop.git\n')
    ab = shutil.copy(os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.en.html"), os.path.join(repo, "reports"))
    okr = shutil.copy(os.path.join(ROOT, "examples", "2026-12-04-sample-weekly-okr.ko.html"), plain)
    L = lambda *x: tool(["ledger.py", *x, "--home", h])
    out = []
    code, o = L("add", ab, "--review", "2026-12-20")
    out.append(("ledger names a project from the git remote", code == 0 and "project  acme/shop  (from the git remote)" in o, o))
    code, o = L("add", ab)
    out.append(("ledger skips a report already recorded", "already recorded" in o, o))
    code, o = L("add", okr)
    out.append(("ledger falls back to the folder name and says how to fix it", "project  reports  (from the folder name)" in o and "rename reports" in o, o))
    code, o = L("rename", "reports", "memo-app")
    out.append(("rename moves a project to its new name", code == 0 and "renamed reports to memo-app: 1 decision(s)" in o, o))
    code, o = L("rename", "memo-app", "memo-app")
    out.append(("rename to the same name changes nothing", code == 0 and "Nothing changed" in o, o))
    code, o = L("rename", "memo-app", "Memo-App")
    code2, o2 = L("ls", "--from", plain)
    out.append(("rename that only changes case keeps the ledger", code == 0 and "decision   광고비를 늘릴지예요" in o2, o + o2))
    L("rename", "Memo-App", "memo-app")
    code, o = L("ls", "--from", plain)
    out.append(("a renamed project sticks to its folder", "decision   광고비를 늘릴지예요" in o, o))
    code, o = L("ls", "--from", os.path.join(repo, "reports"))
    out.append(("ledger keeps the threshold without its label or source link",
                o.count("threshold  In the first week of the rerun") == 1 and "X49" not in o and "광고" not in o, o))
    code, o = L("due", "--from", plain, "--today", "2026-12-21")
    out.append(("due in one project points to other projects", "nothing due" in o and "1 more due in other projects" in o, o))
    code, o = L("due", "--all", "--today", "2026-12-21")
    out.append(("due --all lists every project", "[acme/shop]" in o, o))
    ident = re.search(r"^(D\d{8}-\d+) .*acme/shop", o, re.M).group(1)
    code, o = L("outcome", ident, "--result", "loss")
    out.append(("outcome finds the id in any project", "loss  (acme/shop)" in o, o))
    code, o = L("projects", "--today", "2026-12-21")
    out.append(("projects shows every project with its counts", "2 project(s)" in o and "acme/shop" in o and "memo-app" in o, o))
    code, o = L("rate", "--from", repo)
    out.append(("rate refuses too few outcomes and does not borrow another project's", "Too few to use" in o and "do not borrow" in o, o))
    old = os.path.join(tmp, "old.jsonl")
    with open(old, "w", encoding="utf-8") as f:
        for i in range(11):
            f.write(json.dumps({"id": f"D20261101-{i + 1}", "added": "2026-11-01", "report": f"/x/{i}.html", "kind": "ab", "title": "t",
                                "status": "good", "verdict": "v"}) + "\n")
            f.write(json.dumps({"type": "outcome", "id": f"D20261101-{i + 1}", "result": "win" if i < 3 else "flat", "on": "2026-11-20"}) + "\n")
    code, o = L("import", old, "--project", "acme/shop")
    out.append(("import moves an old per-folder ledger in", "imported 11 decision(s) into acme/shop" in o, o))
    dup = os.path.join(tmp, "dup.jsonl")
    with open(dup, "w", encoding="utf-8") as f:
        for i in (1, 2):
            f.write(json.dumps({"id": f"D20261102-{i}", "added": "2026-11-02", "report": "/y/same.html", "kind": "metric", "title": "t",
                                "status": "hold", "verdict": "v"}) + "\n")
    code, o = L("import", dup, "--project", " dup-test ")
    out.append(("import keeps one entry when the old file lists a report twice, and trims the name", "imported 1 decision(s) into dup-test " in o, o))
    code, o = L("rate", "--from", repo)
    out.append(("rate turns one project's outcomes into a success rate for fpr", "success rate 25.0%  (3/12)" in o and "fpr --success-rate 0.250" in o, o))
    code, o = L("outcome", "nope", "--result", "win")
    out.append(("ledger rejects an unknown decision id", code == 2 and "no decision nope" in o, o))
    code, o = L("rate", "--min", "0")
    out.append(("rate rejects a minimum below 1", code == 2 and "--min must be 1 or more" in o, o))
    # knowledge-local: a copy of cite.py next to a public and a local folder
    sk = os.path.join(tmp, "skill-copy")
    os.makedirs(os.path.join(sk, "scripts"))
    shutil.copy(os.path.join(HERE, "cite.py"), os.path.join(sk, "scripts"))
    shutil.copytree(os.path.join(ROOT, "references", "knowledge"), os.path.join(sk, "references", "knowledge"))
    os.makedirs(os.path.join(sk, "references", "knowledge-local"))
    with open(os.path.join(sk, "references", "knowledge-local", "data-driven.md"), "w", encoding="utf-8") as f:
        f.write("## Local only\n\n### Z01. Local principle: kept on this computer\n- 원칙: 로컬 원칙\n- 보고서에서: 로컬\n- 출처: 저자, 『책』(2020), p.3\n\n"
                "### X03. Twyman again: local wording\n- 출처: 저자, 『책』(2019), p.9\n")
    run_cite = lambda *x: subprocess.run([sys.executable, "-I", os.path.join(sk, "scripts", "cite.py"), *x], capture_output=True, text=True)
    r = run_cite("brief", "Z01")
    out.append(("cite reads a principle that exists only in knowledge-local", r.returncode == 0 and "Local principle" in r.stdout, r.stdout + r.stderr))
    r, b = run_cite("show", "X03"), run_cite("brief", "X03")
    out.append(("cite adds local sources to a public principle and keeps its wording",
                "[local data-driven.md]" in r.stdout and "(2019)" in r.stdout and "Twyman" in b.stdout and "local wording" not in b.stdout, r.stdout[-300:] + b.stdout))
    pkt = os.path.join(tmp, "ab.review.md")
    code, o = tool(["review.py", "brief", os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.en.html")])
    with open(pkt, "w", encoding="utf-8") as f:
        f.write(o)
    out.append(("review packet holds the conclusions and the data table", code == 0 and "Verdict: `hold`" in o and "Reason 1:" in o and "## Data table (step 1)" in o, o[:300]))
    out.append(("review packet leaves out the traps and metric readings", "What it shows" not in o and "What we can say" not in o, o[:300]))
    code, o = tool(["review.py", "done", pkt])
    out.append(("review is not done without findings", code == 1 and "no findings" in o, o))
    with open(pkt, "a", encoding="utf-8") as f:
        f.write("| R1 | blocker | B's share is misstated | stats.py ratio 10850 20950 gives 51.79% | none | rebutted: shown as 51.8% |\n")
        f.write("| R2 | major | refunds may lag | refund count date missing in the data table | add a trap | |\n")
    code, o = tool(["review.py", "done", pkt])
    out.append(("review done flags an open finding and a missing verdict line", code == 1 and "R2: no resolution" in o and "Verdict after review" in o, o))
    t2 = open(pkt, encoding="utf-8").read().replace("| add a trap | |", "| add a trap | fixed: added a refund lag trap card |").replace("Verdict after review: \n", "Verdict after review: hold, unchanged\n")
    with open(pkt, "w", encoding="utf-8") as f:
        f.write(t2)
    code, o = tool(["review.py", "done", pkt])
    out.append(("review done passes when every finding is resolved", code == 0 and "Pass" in o and "blocker 1" in o, o))
    t3 = t2.replace("rebutted: shown as 51.8% |", "rebutted: it looks right |")
    with open(pkt, "w", encoding="utf-8") as f:
        f.write(t3)
    code, o = tool(["review.py", "done", pkt])
    out.append(("a blocker cannot be rebutted without numbers", code == 1 and "only with numbers" in o, o))
    import ledger
    names = ["acme/shop", "acme-shop", "CON", "우리 앱", "a:b*c?"]
    slugs = [ledger.slug(n) for n in names]
    bad = [s for s in slugs if re.search(r'[<>:"/\\|?*]', s) or s.split(".")[0].upper() in ledger.WINDOWS_RESERVED or s.endswith((".", " "))]
    out.append(("project file names are valid on Windows and never collide", not bad and len(set(slugs)) == len(slugs), str(slugs)))
    saved = sys.platform, os.environ.get("APPDATA"), os.environ.get("XDG_DATA_HOME")
    try:
        sys.platform, os.environ["APPDATA"] = "win32", "C:/Users/me/AppData/Roaming"
        win = ledger.default_home()
        sys.platform = "darwin"
        mac = ledger.default_home()
        sys.platform = "linux"
        os.environ.pop("XDG_DATA_HOME", None)
        lin = ledger.default_home()
    finally:
        sys.platform = saved[0]
        for k, v in (("APPDATA", saved[1]), ("XDG_DATA_HOME", saved[2])):
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    ok = (win.parts[-2:] == ("Roaming", "no-cap-metrics") and mac.parts[-2:] == ("Application Support", "no-cap-metrics")
          and lin.parts[-2:] == ("share", "no-cap-metrics"))
    out.append(("the ledger home is the per-user data folder of each OS", ok, f"{win} | {mac} | {lin}"))
    return out


def tool(args):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, args[0]), *args[1:]], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def run(path, *flags):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check"), path, *flags], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def main():
    good = open(GOOD, encoding="utf-8").read()
    ab = open(AB, encoding="utf-8").read()
    year = open(YEAR, encoding="utf-8").read()
    code, out = run(GOOD, "--strict")
    if code != 0:
        print("The example report does not pass without warnings to begin with:\n" + out)
        return 1
    bad = 0
    lang_cases = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, mutate, expect, flags, base in ([(*c, (), good) for c in CASES] + [(*c, ("--strict",), good) for c in WARNS]
                                                  + [(*c, ("--strict", "--against=" + GOOD), good) for c in AGAINST]
                                                  + [(*c, ("--strict",), ab) for c in AB_WARNS]
                                                  + [(*c, (), year) for c in YEAR_CASES]
                                                  + [(*c, ("--strict",), year) for c in YEAR_WARNS]):
            text = mutate(base)
            if text == base:
                print(f"- [skipped] {name}: found nothing to change in the example")
                bad += 1
                continue
            path = os.path.join(tmp, "case.html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            code, out = run(path, *flags)
            if code == 1 and expect in out:
                print(f"- [caught] {name}")
            else:
                bad += 1
                print(f"- [missed] {name}: exit code {code}, expected '{expect}'")
        lang_cases += banned_cases(good, tmp)
        lang_cases += cjk_cases(tmp)
        lang_cases += term_cases(tmp)
        lang_cases += locale_cases() + guardrail_cases(tmp) + particle_cases(tmp) + doc_cases()
        lang_cases += ledger_cases(tmp) + ja_adverb_cases(tmp)
    l10n.use("ko")  # the term and role cases are Korean samples
    for name, src, expect in TERMS:
        out, n = wrap_terms(src)
        ok = (expect in out) if isinstance(expect, str) else n == expect
        print(f"- [{'ok' if ok else 'wrong'}] {name}" + ("" if ok else f": wrapped {n}"))
        bad += 0 if ok else 1
    for name, src, expect in ROLE_TAGS:
        out, _, _ = tag_roles(src)
        ok = expect in out
        print(f"- [{'ok' if ok else 'wrong'}] {name}")
        bad += 0 if ok else 1
    folded = fold_glossary('<dl class="glossary"><dt>SRM</dt><dd>x</dd><dt>MDE</dt><dd>y</dd></dl>')
    ok = '<summary>용어 2개</summary>' in folded and fold_glossary(folded) == folded
    print(f"- [{'ok' if ok else 'wrong'}] glossary list folds into a details block (one layer even when run twice)")
    bad += 0 if ok else 1
    l10n.use(l10n.DEFAULT)
    for name, args, want, expect in TOOLS:
        code, out = tool(args)
        if code == want and expect in out:
            print(f"- [ok] {name}")
        else:
            bad += 1
            print(f"- [wrong] {name}: exit code {code} (expected {want}), expected '{expect}'")
    lang_cases = number_cases() + skeleton_cases() + lang_cases
    for name, ok, why in lang_cases:
        print(f"- [{'ok' if ok else 'wrong'}] {name}" + ("" if ok else f": {why}"))
        bad += 0 if ok else 1
    total = (len(CASES) + len(WARNS) + len(AGAINST) + len(AB_WARNS) + len(YEAR_CASES) + len(YEAR_WARNS) + len(TOOLS) + len(TERMS)
             + len(ROLE_TAGS) + 1 + len(lang_cases))
    print(f"\n{'Fail' if bad else 'Pass'}: {total - bad}/{total}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
