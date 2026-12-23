#!/usr/bin/env python3
"""Checks that scripts/check catches what it must. Breaks the example reports on purpose, runs the checker and expects the failure.
The calculation and chart scripts run on inputs with known values; their output and exit code are checked.
Language cases check number formats per language, the localized skeleton and banned words per language.

Usage: python3 -I scripts/selftest.py   (exit code 1 if any case is missed)
"""
import concurrent.futures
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


def unglue_text(t):
    """Removes the first word joiner in running text (term tooltips carry them too, and the checker reads text, not tooltips)."""
    for m in re.finditer(r"([)%](?:</[a-z]+>)*)\u2060", t):
        if t.rfind("<", 0, m.start()) < t.rfind(">", 0, m.start()):
            return t[:m.start()] + m.group(1) + t[m.end():]
    return t


def sub(pattern, repl, count=1):
    return lambda t: re.sub(pattern, repl, t, count=count, flags=re.S)


def swap_forms(t):
    """Hides the trapezoid panel of the funnel view switch and shows the bars instead."""
    t = t.replace('id="p-fv-0" role="tabpanel" aria-labelledby="t-fv-0">', 'id="p-fv-0" role="tabpanel" aria-labelledby="t-fv-0" hidden>', 1)
    return t.replace('id="p-fv-1" role="tabpanel" aria-labelledby="t-fv-1" hidden>', 'id="p-fv-1" role="tabpanel" aria-labelledby="t-fv-1">', 1)


# The example reports are Korean, so the strings swapped in below are Korean sample text.
CASES = [
    ("no background section", sub(r'<section id="context".*?</section>\s*', ""), "is missing: what the service is"),
    ("background without where to look", sub(r'(<ol class="ctx-focus">).*?(</ol>)', r"\1\2"), "needs 'where to look'"),
    ("verdict line written as a topic", sub(r'(<p class="verdict-line">).*?(</p>)', r"\1주간 지표 리뷰\2"), "is a topic, not a claim"),
    ("SRM failed but the verdict is not hold", sub(r'(<section id="verdict" class="verdict" data-status=")warn"', r'\1warn" data-srm="fail"'), "SRM failed"),
    ("metric definitions without a goal row", sub(r'\s*<dt>목표</dt><dd data-basis="assumed">.*?</dd>', ""), "do not name the goal"),
    ("goal row without data-basis", sub(r'(<dd) data-basis="assumed"', r"\g<1>"), "has no data-basis"),
    ("stated goal without the document", sub(r'data-basis="assumed"', 'data-basis="stated"'), "needs data-doc"),
    ("assumed goal with a go verdict", sub(r'(<section id="verdict" class="verdict") data-status="warn"', r'\g<1> data-status="good"'), "caps the verdict at warn"),
    ("term tooltip with an empty definition", sub(r'(<span class="term"[^>]*?)data-def="[^"]*"', r'\g<1>data-def=""'), "empty definition (data-def)"),
    ("term tooltip not reachable by keyboard", sub(r'(<span class="term") tabindex="0"', r"\g<1>"), "tabindex"),
    ("rate differs from numerator/denominator", sub(r'(data-k="408" data-n="2400">)17\.0%', r"\g<1>18.0%"), "the shown value"),
    ("rate without n", sub(r'(<p class="verdict-why">)', r"\g<1>전환율이 42% 로 올랐어요. "), "a rate without n"),
    ("rate whose denominator is not visible", sub(r'<p class="kpi-n">가입 408명/방문 기기 2,400대', '<p class="kpi-n">기기 기준'), "the denominator 2400"),
    ("change differs from before and after", sub(r'(data-from="430" data-to="520">)\+20\.9%', r"\g<1>+30.9%"), "the shown change"),
    ("interval differs from the recomputed one", sub(r'(data-dci="244/3050>408/2400"[^>]*>)\+7\.2', r"\g<1>+6.2"), "the shown interval"),
    ("sentence span inside another", sub(r'<span class="snt">', '<span class="snt"><span class="snt">x</span> ', 1), "sits inside another"),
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
    ("status without a word", sub(r'(<p class="badge" data-status="bad">)하한선 미달', r"\g<1>"), "status has no word"),
    ("unknown status value", sub(r'(<p class="badge" )data-status="hold"', r'\g<1>data-status="maybe"'), "not a valid value"),
    ("confidence word mismatch", sub(r'(<p class="kpi-conf" )data-level="mid"', r'\g<1>data-level="low"'), "confidence word does not match"),
    ("chart without a table", sub(r'<details class="table-view">.*?</details>', ""), "table or legend"),
    ("dark mode added back", sub(r"</style>", "@media (prefers-color-scheme:dark){:root{--bg:#191919}}</style>"), "has dark mode values"),
    ("display button added back", sub(r"(<header class=\"top\">)", r'\g<1><button class="theme" id="theme" type="button">화면</button>'), "display (theme) button"),
    ("broken internal link", sub(r'href="#t-wau"', 'href="#t-none"'), "link target does not exist"),
    ("trap without certainty", sub(r'(<div class="trap-head">(?:(?!</div>).)*?<span class="certainty">)확인(</span>)', r'\g<1>아마\g<2>'), "give each caveat a certainty"),
    ("no decision supported", sub(r"<dt>지원할 의사결정</dt><dd>.*?</dd>", ""), "decision this report supports"),
    ("empty decision supported", sub(r"(<dt>지원할 의사결정</dt><dd>).*?(</dd>)", r"\g<1>\g<2>"), "decision this report supports"),
    ("numerator above denominator", sub(r'data-k="408" data-n="2400">17\.0%', 'data-k="2400" data-n="408">588.2%'), "between 0 and the denominator"),
    ("unnamed figure", sub(r'(<div class="bars-body" role="img") aria-label="[^"]*"', r"\g<1>"), "has no aria-label"),
    ("text set below 12px", sub(r'<p class="verdict-why">', '<p class="verdict-why" style="font-size:10px">'), "smaller than 12px"),
    ("template text size reduced", sub(r"\.c-val\{font-weight:600\}", ".c-val{font-weight:600;font-size:10.5px}"), "smaller than 12px"),
    ("no spacing tokens", sub(r"--space-4:16px;", ""), "spacing tokens"),
    ("reference labels overlap", sub(r'style="left:66\.67%" data-ref="target">목표', 'style="left:40.00%" data-ref="target">목표'), "labels overlap"),
    ("SVG text that shrinks with width", sub(r'(<section id="funnel"[^>]*>)', r'\g<1><svg viewBox="0 0 100 20"><text x="0" y="10">가</text></svg>'), "holds <text>"),
    # Reading strip: every evidence section says what we see, so what, now what before its charts
    ("section without a reading strip", sub(r'<dl class="sowhat">.*?</dl>\s*', ""), "has no reading strip"),
    ("judgment without a certainty", sub(r'(<p class="sw-call">(?:(?!</p>).)*?)<span class="certainty">[^<]*</span>', r"\g<1>"), "needs a certainty"),
    ("judgment without a state", sub(r'(<p class="sw-call">)<span class="badge"[^>]*>[^<]*</span>', r"\g<1>"), "needs a state"),
    ("judgment without a sentence", sub(r'(<div class="sw-judge">.*?</p>)<p>[^<]*(?:<[^>]*>[^<]*)*?</p>(</dd>)', r"\g<1>\g<2>"), "no sentence saying what it means"),
    ("section action without owner and date", sub(r'(<div class="sw-act"><dt>[^<]*</dt><dd><p class="what">[^<]*</p>)<p class="meta">.*?</p>', r"\g<1>"), "who, by when"),
    ("next action link not expanded", sub(r' data-next-done="1"', ""), "data-next was not expanded"),
    # One metric, one value, one signal, one name
    ("one metric with two values for one period", sub(r'(data-obs="[^"]*&quot;p&quot;:&quot;11/27~12/3&quot;,&quot;k&quot;:)408', r"\g<1>409"), "One metric shows one value per period"),
    ("one metric with two signals", sub(r'(class="chart signals"[^>]*data-sigs="[^"]*&quot;d7&quot;:&quot;)below', r"\g<1>none"), "one baseline window and one judged window"),
    ("metric card named differently from the dictionary", sub(r'(<article class="metric" id="m-d7"[^>]*>.*?<h4>)D7 리텐션', r"\g<1>7일 재방문율"), "One metric keeps one name"),
    ("chart metric missing from the dictionary", sub(r'<tr data-metric="wau">', '<tr data-metric="wau2">'), "is not in the metric dictionary"),
    # Holds the charts apply and the text must not undo
    ("campaign scaled without spend", sub(r'<tr data-call="hold">', '<tr data-call="scale">'), "a campaign row says scale without"),
    ("scale verdict without spend for every campaign", sub(r'(<section id="verdict" class="verdict")', r'\g<1> data-call="scale"'), "Without spend there is no scale-up or cut call"),
    ("target-reach call under 8 points", sub(r'data-pace="hold" data-points="1"', 'data-pace="reach" data-points="1"'), "there is no trend and no target-reach call"),
    ("section judged good while its progress chart holds", sub(r'(<section id="pace".*?class="sw-judge".*?<span class="badge" data-status=")bad', r"\g<1>good"), "holds its call"),
    # Drop-off and segment charts: what they compute and hold back cannot be undone by hand
    ("computed card title changed by hand", sub(r'(<h3 data-claim="1">)방문에서 가입 화면', r"\g<1>방문에서 가입"), "differs from the claim its chart computed"),
    ("funnel form shown first is not the trapezoid", swap_forms, "the funnel form shown first must be the trapezoid"),
    ("trapezoid drawn wider than its count", sub(r'(<tr[^>]*data-v="960">(?:(?!</tr>).)*?<polygon points=")30\.000,0 70\.000,0', r"\g<1>20.000,0 80.000,0"), "is not as wide as its count"),
    ("step colored while its difference interval includes 0", sub(r'<tr class="st-unclear" data-call="unclear"', '<tr class="st-worse" data-call="worse"'), "the interval of its difference includes 0"),
    ("cell on fewer than 30 marked against the average", sub(r'data-mark="small"( data-ck="8" data-cn="20")', r'data-mark="down"\g<1>'), "a cell on fewer than 30 is marked"),
    ("opportunity without its simple arithmetic note", sub(r'<p class="note op-simple">.*?</p>', ""), "must say it is simple arithmetic"),
    ("signal plot shrunk below 160px", sub(r'data-plot-h="200"', 'data-plot-h="64"'), "a signal plot is under 160px"),
    ("signal plot without its values beside it", sub(r'<div class="sg-y" aria-hidden="true">.*?</div>', ""), "has no values beside it"),
    ("overlapping change marked as worked", sub(r'(<tr id="ev-1" data-overlap=")0(".*?data-result=")unknown', r"\g<1>2\g<2>win"), "cannot be credited to one of them"),
]

# The diagnosis ladder (references/writing.md section 3-4): a card that is not good reads, explains with rival causes and tests one
WAU_DIAG = r'(<article class="metric" id="m-wau"(?:(?!</article>).)*?)'
CASES += [
    ("warn card without a diagnosis ladder", sub(WAU_DIAG + r'<div class="diag" data-dg="1">.*?\n</div>', r"\g<1>"), "has no diagnosis ladder"),
    ("ladder left unrendered", sub(r'<div class="diag" data-dg="1">', '<div class="diag">'), "was not rendered"),
    ("reading without the healthy pattern", sub(r'<dd class="dg-norm">.*?</dd>', '<dd class="dg-norm"></dd>'), "the healthy pattern of this chart"),
    ("reading without the current state", sub(r'<dd class="dg-now">.*?</dd>', '<dd class="dg-now"></dd>'), "where the chart is now"),
    ("only one cause hypothesis", sub(WAU_DIAG + r'<div class="dg-hyp" role="listitem" id="h-wau-1".*?</details></div>', r"\g<1>"), "the diagnosis has 1 cause hypotheses"),
    ("hypothesis without supporting evidence", sub(r'<dd class="dg-for">.*?</dd>', '<dd class="dg-for"></dd>'), "no supporting evidence"),
    ("hypothesis without contrary evidence", sub(r'<dd class="dg-against">.*?</dd>', '<dd class="dg-against"></dd>'), "no contrary evidence"),
    ("test pointing at no hypothesis", sub(r'(<div class="dg-tier dg-test") data-hyp="[^"]*"', r'\g<1> data-hyp="h-none"'), "which is not in this diagnosis"),
    ("test without a valid date", sub(r'(<div class="dg-tier dg-test" data-hyp="[^"]*") data-by="[^"]*"', r'\g<1> data-by="12/12"'), "no valid check date"),
    ("two tests in one ladder", sub(r'(<div class="dg-tier dg-test".*?</p></div>)', r"\g<1>\g<1>"), "Write exactly one"),
    ("test without a prediction", sub(r'<dd class="dg-predict">.*?</dd>', '<dd class="dg-predict"></dd>'), "no pre-registered prediction"),
    ("test without a rejection criterion", sub(r'<dd class="dg-kill">.*?</dd>', '<dd class="dg-kill"></dd>'), "no rejection criterion"),
    ("test without what we learn if rejected", sub(r'<dd class="dg-learn">.*?</dd>', '<dd class="dg-learn"></dd>'), "no lesson for when it is rejected"),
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
    ("chart card title is a label", sub(r"<h3>광고 가입자의 D7 재방문은[^<]*</h3>", "<h3>D7 리텐션</h3>"), "is a label"),
    ("guess sentence in a confirmed card", sub(r'<span class="certainty">추측</span>', '<span class="certainty">확인</span>'), "a confirmed card holds a"),
    ("confirmed card on back-calculated numbers only", all_approx, "every calculation in a confirmed card rests on back-calculated"),
    ("metric definitions do not state back-calculation", lambda t: re.sub(r'(<section id="conditions".*?</section>)', lambda m: m.group(1).replace("역산", "계산"), t, count=1, flags=re.S), "but the metric definitions do not say"),
    ("metric definitions do not state the rule of three", lambda t: re.sub(r'(<section id="conditions".*?</section>)', lambda m: m.group(1).replace("3의 법칙", "어림 규칙"), t, count=1, flags=re.S), "but the metric definitions do not say so"),
    ("back-calculated big number with high confidence", sub(r'(<p class="kpi-value"><span[^>]*data-k="290" data-n="520")(>.*?<p class="kpi-conf" )data-level="mid"(.*?)신뢰도 중간',
                                                           r'\g<1> data-approx="k"\g<2>data-level="high"\g<3>신뢰도 높음'), "Back-calculated values go up to mid only"),
    ("long main text sentence", sub(r'(<p class="takeaway">)', r"\g<1>" + LONG), "a main text sentence has"),
    ("two glosses on one line", sub(r'(<p class="verdict-why">)', r"\g<1>코호트(같은 주 가입 묶음)와 퍼널(단계별 남는 비율)을 봐요. "), "2 glosses in parentheses"),
    ("degree adverb", sub(r'(<p class="verdict-why">)', r"\g<1>아주 낮아요. "), "degree adverb"),
    ("translationese habit", sub(r'(<p class="verdict-why">)', r"\g<1>광고에 대해 다시 봐요. "), "habit pattern"),
    ("word to avoid", sub(r'(<p class="verdict-why">)', r"\g<1>해적 지표로 보면 그래요. "), "use the term 'AARRR'"),
    ("long direct quote", sub(r'(<p class="metric-read">)', r"\g<1><q>가입한 사람의 대부분이 첫날 하루만 쓰고 다시 돌아오지 않는다는 것이 이번 분기의 가장 큰 문제였다</q> "), "a direct quote of"),
    ("particle cut off after a parenthesis", lambda t: unglue_text(t), "can fall to the next line"),
    ("only two caveats", sub(r'<article class="trap" id="t-(?:wau|season)"[^>]*>.*?</article>', "", count=2), "3 or more caveats"),
    ("no gaps section", sub(r'<section id="gaps".*?</section>', ""), "a data gaps and follow-up tests section (#gaps)"),
    ("rate trend drawn as bars", sub(r'class="chart bars line-ci"', 'class="chart bars"'), "a rate trend is drawn as bars"),
    ("no views table", sub(r'<table class="views">', "<table>"), "five views table"),
    ("one view row removed", sub(r'<tr data-view="business">.*?</tr>', ""), "'business and strategy'"),
    ("uncovered view with nothing needed", sub(r'(<tr data-view="business">.*?<td>없음</td><td>).*?(?=</td>)', r"\g<1>"), "nor what is needed to see it"),
    ("no time grain in the metric definitions", sub(r"<dt>기간 단위</dt><dd>.*?</dd>", ""), "the time grain in the metric definitions"),
    ("sections out of the order of the four groups", sub(r'(<section id="summary"[^>]*data-q=")now"', r'\g<1>trust"'), "in the order of the four groups"),
    ("state on a rate from fewer than 30", sub(r'(<p class="kpi-value"><span[^>]*data-k="0" data-n=")40"', r'\g<1>20"'), "Under 30 the state is hold"),
    ("difference and interval decimals differ", sub(r'(data-from="8" data-to="17"[^>]*>)\+9\.0%p', r"\g<1>+9.00%p", count=0), "different decimal places"),
]


WARNS += [
    ("prediction without a number", sub(r'<dd class="dg-predict">.*?</dd>', '<dd class="dg-predict">유지 사용자가 늘어요.</dd>'), "the prediction has no number"),
    ("test dated before the report", sub(r'(<div class="dg-tier dg-test" data-hyp="[^"]*") data-by="[^"]*"', r'\g<1> data-by="2026-02-02"'), "before the report date"),
]


# Against the previous version (the example as is), catches a version with supporting text removed. Runs with --against
WARNS += [
    ("term not wrapped in a tooltip", sub(r'<span class="term"[^>]*>([^<]*)</span>', r"\g<1>"), "not wrapped in a tooltip"),
]

sys.dont_write_bytecode = True  # the skill folder may be shared or read-only
sys.path.insert(0, HERE)
from fill import fold_glossary, split_sentences, tag_roles, wrap_terms  # noqa: E402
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
AFTER = ('<html><body><header class="top"></header><main><section id="verdict"></section>'
         '<section id="decision"></section>\n<nav class="jump"><a href="#traps">해석 시 유의점</a></nav>\n{}</main></body></html>')
ROLE_TAGS = [
    ("roles from title words", MAIN.format('<section id="metrics" class="block"><div class="card"><h3>소셜광고 CAC 가 올랐어요</h3></div></section>'), 'data-roles="marketing,finance"'),
    ("trust group always shown", MAIN.format('<section id="metrics" class="block"><div class="group" data-view="trust"><div class="card"><h3>배정 비율</h3></div></div></section>'), 'data-roles="all"'),
    ("explicit roles win", MAIN.format('<section id="metrics" class="block"><div class="card" data-roles="cs"><h3>CAC</h3></div></section>'), 'data-roles="cs"><h3>'),
    ("the bar is built where the jump nav sits, contents row first", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '</header>\n<div class="bar" id="bar">\n<div class="bar-row bar-jump">\n  <div class="scroller"><span class="bar-label">목차</span><nav class="jump"'),
    ("role chips in the second row, status line last", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '</div>\n</div>\n<div class="bar-row bar-roles">\n  <div class="scroller"><div class="roles"'),
    ("the bar closes after the status line", MAIN.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), 'aria-live="polite"></p>\n</div>\n<main>'),
    ("the bar follows the decision when the nav sits there", AFTER.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '<section id="decision"></section>\n<div class="bar" id="bar">'),
    ("the contents start with a link back to the verdict", AFTER.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '<nav class="jump">\n  <a href="#verdict">판정</a><a href="#traps">해석 시 유의점</a></nav>'),
    ("the header stays as written", AFTER.format('<section id="traps" class="block"><article class="trap"><h3>심슨</h3></article></section>'), '<header class="top"></header><main>'),
    ("jump links keep their names", MAIN.replace('<nav class="jump"></nav>', '<nav class="jump"><a href="#gaps">데이터 공백과 후속 실험</a></nav>').format('<section id="gaps" class="block"><div class="card"><h3>데이터 공백</h3></div></section>'), '<a href="#gaps">데이터 공백과 후속 실험</a>'),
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
    ("A/B without a funnel section", lambda t: re.sub(r'<a href="#funnel">퍼널</a>', "", re.sub(r'<section id="funnel".*?</section>', "", t, count=1, flags=re.S)), "a funnel section (the metrics span"),
    ("A/B without an SRM test", lambda t: t.replace("카이제곱", "검정 값"), "an SRM test"),
    ("A/B without a re-test sample size", lambda t: t.replace("군당 표본", "필요한 수"), "a re-test sample size"),
]


# Decision quality (references/stats-checklist.md sections 15 and 16, references/frameworks.md sections 10 to 12, references/review.md)
def abnormal_base(t):
    """Lists the declared base as abnormal too."""
    m = re.search(r'(<dd[^>]*?)data-baseline="([^"]*)"', t)
    if not m:
        return t
    t = re.sub(r'(<dd[^>]*?data-baseline="[^"]*")[^>]*?(>)', lambda g: re.sub(r'\sdata-abnormal="[^"]*"', "", g.group(1)) + g.group(2), t, count=1)
    return t.replace(f'data-baseline="{m.group(2)}"', f'data-baseline="{m.group(2)}" data-abnormal="{m.group(2)}"', 1)


def second_base(t):
    """Copies the first d macro of the body with another base, outside any data-alt-baseline."""
    m = re.search(r'<span data-src="\d+" data-m="d" class="delta" data-from="([^"]*)" data-to="([^"]*)"[^>]*>[^<]*</span>', t)
    if not m:
        return t
    copy = m.group(0).replace(f'data-from="{m.group(1)}"', f'data-from="{float(m.group(1)) + 1:g}"', 1)
    return re.sub(r'(<p class="takeaway">)', lambda g: g.group(1) + copy + " ", t, count=1)


def all_unassigned(t):
    """Every owner of the decision panel becomes 'to be assigned'."""
    return re.sub(r'(<div class="panel next">.*?</ol>)', lambda m: re.sub(r"(<span>담당 <b>)[^<]*(</b>)", r"\g<1>데이터 담당(지정 필요)\g<2>", m.group(1)), t, count=1, flags=re.S)


CASES += [
    ("declared base listed as abnormal", abnormal_base, "is listed as abnormal"),
    ("ladder test with a gap and no unclear zone", sub(r'<div><dt>판단 보류 구간</dt><dd class="dg-unclear">.*?</dd></div>', ""), "share no boundary"),
]
WARNS += [
    ("one value compared with two bases", second_base, "different bases"),
    ("comparisons without a declared base", sub(r'\sdata-baseline="[^"]*"', ""), "do not declare the base"),
    ("segment comparison without its design", sub(r'(<section[^>]*?)\sdata-design="observational"', r"\g<1>", count=0), "does not say how they were formed"),
    ("observational comparison called an experiment", sub(r'(<p class="note design-note" data-design="observational">.*?</p>)', r"\g<1><p>캠페인 실험 결과예요.</p>"), "is called '실험'"),
    ("sizing without its eligible population", sub(r'(<section id="gaps"[^>]*>)', r'\g<1><table data-sizes="D7 리텐션" data-next="1"><tr><td>표본</td></tr></table>'), "does not state the eligible weekly population"),
    ("sizing on another metric than its action", sub(r'(<section id="gaps"[^>]*>)', r'\g<1><table data-sizes="다른 지표" data-eligible="300" data-next="1"><tr><td>표본</td></tr></table>'), "One goal metric from sizing to the action"),
    ("below-floor count that disagrees with the scorecard", sub(r'(<section id="summary"[^>]*?data-chip=")[^"]*"', r'\g<1>하한선 미달 9"'), "says 9 below the floor"),
    ("absence claim without a number", sub(r'(<section id="context"[^>]*>\s*<h2>[^<]*</h2>)', r"\g<1><p>첫 사용 단계에 병목은 없어요.</p>"), "is asserted without a number"),
    ("threshold without a decision owner", sub(r'(<p class="threshold")\sdata-owner="[^"]*"', r"\g<1>"), "names no decision owner"),
    ("every next action unassigned", all_unassigned, "are unassigned"),
]
AB_WARNS += [
    ("ad spend decision without a cost metric", sub(r'(<p class="reco-line">)', r"\g<1>광고 캠페인 예산을 늘려요. "), "no cost metric"),
]


DAILY = os.path.join(ROOT, "examples", "2026-12-05-sample-commerce-year.data", "daily.csv")
SEVENTY = '{"label":"Visits","unit":"users","points":[' + ",".join(
    '{"d":"2026-%02d-%02d","v":%d}' % (((1, 1 + i) if i < 31 else (2, i - 30) if i < 59 else (3, i - 58)) + (100 + i,)) for i in range(70)) + "]}"
DELTA_MARGIN = '{"label":"Difference","rows":[{"name":"CVR","a":[484,10100],"b":[551,10850]}],"lines":[{"label":"Practical margin","value":0.5,"assumed":true}]}'
FUNNEL3 = '{"steps":[{"name":"Visit","value":1000,"unit":"devices"},{"name":"Sign-up","value":240,"unit":"users"},{"name":"Order","value":120,"unit":"users"}]}'
STEPS5 = ('{"steps":[{"name":"Visit","value":2400,"prev":3050,"unit":"devices"},{"name":"Sign-up screen","value":960,"prev":1070,"unit":"devices"},'
          '{"name":"Sign-up","value":408,"prev":244,"unit":"users"},{"name":"Used on sign-up day","value":290,"prev":171,"unit":"users"},'
          '{"name":"Saved 2 notes","value":150,"prev":118,"unit":"users"}]}')
LEAVERS = ('{"unit":"users","parts":[{"name":"Saved a note, then left","value":82,"kind":"ok"},{"name":"Signed up, never used","value":54,"kind":"unused"},'
           '{"name":"Last sync failed","value":8,"kind":"failed"},{"name":"Hit the free storage limit","value":4,"kind":"exhausted"}]}')
SEGS = ('{"segment_label":"channels","steps":[{"name":"Visit","unit":"devices"},{"name":"Sign-up screen","unit":"devices"},{"name":"Sign-up","unit":"users"},'
        '{"name":"Used on sign-up day","unit":"users"},{"name":"Saved 2 notes","unit":"users"}],"parts":[{"name":"Search ads","values":[420,230,96,72,50]},'
        '{"name":"Social ads A","values":[380,150,84,52,14]},{"name":"Social ads B","values":[200,60,30,20,8]},{"name":"Non-ad","values":[1400,520,198,146,78]},'
        '{"name":"Tiny","values":[40,6,4,2,1]}]}')
SIGNALS = ('{"rows":[{"name":"D7","pairs":[[38,250],[44,262],[40,248],[36,240],[43,255],[39,251],[41,256],[12,244]]},'
           '{"name":"Use rate","pairs":[[168,240],[178,251],[163,236],[176,249],[170,244],[181,255],[172,248],[180,256]]}]}')
# Chart and stats cases run in the default language (English)
TOOLS = [
    ("cost per retained user pairs spend and people of the same weeks", ["charts.py", "campaigns", '{"reuse":{"goal":15},"currency_unit":" KRW","rows":[{"name":"S","k":222,"n":1200,"spend":615000,"cohort":{"k":32,"n":140,"spend":858000}}]}'], 0, "26,812 KRW"),
    ("without the cohort's spend it is today's cost over the cohort's rate", ["charts.py", "campaigns", '{"reuse":{"floor":10},"currency_unit":" KRW","rows":[{"name":"S","k":100,"n":1200,"spend":615000,"cohort":{"k":32,"n":140}}]}'], 0, "26,906 KRW"),
    ("two undecided rows share one note", ["charts.py", "delta", '{"rows":[{"name":"d1","a":[29,1000],"b":[33,1000]},{"name":"d2","a":[30,1000],"b":[33,1000]}]}'], 0, "2 rows include 0"),
    ("four undecided rows share one note", ["charts.py", "delta", '{"rows":[{"name":"d1","a":[29,1000],"b":[33,1000]},{"name":"d2","a":[30,1000],"b":[33,1000]},{"name":"d3","a":[31,1000],"b":[33,1000]},{"name":"d4","a":[32,1000],"b":[33,1000]}]}'], 0, "4 rows include 0"),
    ("a failed guardrail of a running test says it does not ship", ["charts.py", "decision_rule", '{"metric":"cvr","set_on":"2026-05-01","running_until":"May 28","checks":[{"kind":"guardrail","name":"Refunds","pass":false}]}'], 0, "it does not ship now"),
    ("history in hand shortens the wait", ["stats.py", "size", "0.031", "0.040", "--have", "9600", "--weekly-per-arm", "1200"], 0, "with 9,600 of the base already in hand"),
    ("cost per result carries the interval of its count", ["stats.py", "cost", "590000", "55", "--goal", "8000"], 0, "95% CI 8,241 to 14,240)\ngoal 8,000: over the goal"),
    ("zero results still bound the cost", ["stats.py", "cost", "142000", "0", "--goal", "8000"], 0, "at least 38,494"),
    ("more budget is judged by the extra results", ["stats.py", "cost", "1497000", "169", "--from", "1310000", "166"], 0, "cost of one extra result  62,333"),
    ("extra results that may be none are reported as counts", ["stats.py", "cost", "1497000", "169", "--from", "1310000", "166"], 0, "Report the two counts (166 to 169 for +14.3% spend)"),
    ("the line for a step counts only the added money", ["stats.py", "cost", "615000", "101", "--goal", "8000", "--next", "900000"], 0, "line for the step: 137 results or more"),
    ("the exact and the fast count interval agree at 200", ["stats.py", "cost", "1000000", "200", "--goal", "5000"], 0, "95% CI 4,353 to 5,772"),
    ("a new campaign enters a mix split as mix", ["stats.py", "mix", "a:231/2178,b:17/184", "a:300/1386,b:18/160,c:0/236"], 0, "new, counted as mix"),
    ("a campaign over the cost goal is cut without its cohort", ["charts.py", "campaigns", '{"reuse":{"floor":10},"result":{"label":"Cost per lesson","goal":8000},"rows":[{"name":"B","k":0,"n":236,"spend":142000,"results":0}]}'], 0, 'data-call="cut" data-why="cost_over"'),
    ("a changed definition is not an improvement", ["charts.py", "signals", '{"x":["1","2","3","4","5","6","7"],"baseline":6,"judge":1,"rows":[{"name":"CVR","changed":"event moved","pairs":[[240,3100],[251,3180],[236,3050],[249,3120],[244,3010],[255,3150],[508,2400]]}]}'], 0, "Definition changed, not comparable"),
    ("two looks at 5% give 8.3% false wins", ["stats.py", "peek", "7", "14", "--p", "0.037"], 0, "either look   8.3%"),
    ("a false win for the new version is half of that", ["stats.py", "peek", "7", "14"], 0, "false wins for the new version       4.2%"),
    ("a segment whose denominator alone moved is named", ["stats.py", "mix", "organic:728/13712,paid:767/16080,referral:315/4512,direct:311/14855", "organic:373/6810,paid:398/8055,referral:153/2252,direct:164/3239"], 0, "Check direct first: against the other segments its denominator went down 56%"),
    ("a test in the middle is projected from what is in hand", ["stats.py", "project", "--done", "428", "14028", "490", "14024", "--recent", "306", "10033", "309", "10029", "--left", "14000", "--lift", "0.10"], 0, "at the recent rate       A ends at 855 (3.05%), B at 921 (3.29%); chance that B is +10% or more above A: 34%"),
    ("the cost of waiting counts only the traffic without B", ["stats.py", "project", "--done", "428", "14028", "490", "14024", "--recent", "306", "10033", "309", "10029", "--left", "14000", "--lift", "0.10"], 0, "+4 at the recent rate, +62 at the rate so far"),
    ("a projection needs one goal", ["stats.py", "project", "--done", "1", "10", "2", "10", "--left", "10"], 2, "give the goal as"),
    ("a guardrail row is compared with its own limit", ["charts.py", "delta", '{"rows":[{"name":"Return","a":[2373,7585],"b":[2440,7623]},{"name":"Opt-out","a":[189,9485],"b":[251,9593],"limit":0.5}],"lines":[{"value":2}]}'], 0, "may be inside or over the limit"),
    ("the early limit names its method", ["stats.py", "peek", "7", "14"], 0, "Pocock limit is 0.029"),
    ("an early stop at half needs p of 0.005", ["stats.py", "peek", "7", "14"], 0, "0.0052  (O'Brien-Fleming limit, then 0.048 at the end"),
    ("a finished test has no early look", ["stats.py", "peek", "14", "14"], 2, "less than the planned total"),
    ("a lift that sits in the first days is caught", ["stats.py", "fade", "--early", "122", "3995", "181", "3995", "--late", "306", "10033", "309", "10029"], 0, "not the same in both parts"),
    ("a steady lift is not called a fade", ["stats.py", "fade", "--early", "120", "4000", "140", "4000", "--late", "300", "10000", "350", "10000"], 0, "Not shown to differ"),
    ("threshold --vs reads --expected", ["stats.py", "threshold", "28000", "--vs", "856", "28000", "--expected", "0.034"], 0, "if the true rate is 3.40%: higher 68%"),
    ("every stats.py help prints", ["stats.py", "fpr", "--help"], 0, "--success-rate"),
    ("a search without a full match offers the closest", ["cite.py", "find", "funnel", "zzqx"], 0, "no item has all 2 words"),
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
    ("false positive risk says its power is assumed", ["stats.py", "fpr", "--success-rate", "0.10"], 0, "power 0.80 (assumed"),
    ("false positive risk with the power the test had", ["stats.py", "fpr", "--success-rate", "0.10", "--test", "0.0305", "0.10", "28000"], 0, "power 0.5"),
    ("the days are tested without a chosen cut", ["stats.py", "fade", "--early", "20", "100", "40", "100", "--late", "40", "200", "40", "200", "--days", "20", "100", "40", "100", "20", "100", "20", "100", "20", "100", "20", "100"], 0, "without choosing a cut, do the days differ?  p = 0.0"),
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
    ("mix against labelled bases names the normal one", ["stats.py", "mix", "--base", "wk1=a:20/100,b:10/100", "--base", "wk2=a:5/100,b:8/100", "--abnormal", "wk2", "a:25/100,b:12/100"], 0, "is a sensitivity check only. Write the change, the split and any 'main driver' claim against wk1"),
    ("mix against labelled bases prints each segment's own interval", ["stats.py", "mix", "--base", "wk1=a:20/100,b:10/100", "a:25/100,b:12/100"], 0, "+5.00 pp (-6.60 pp ~ +16.44 pp)"),
    ("mix with --base takes only the comparison", ["stats.py", "mix", "--base", "wk1=a:20/100,b:10/100", "a:25/100,b:12/100", "a:1/10,b:1/10"], 2, "with --base, give only the comparison"),
    ("abnormal label must name a base", ["stats.py", "mix", "--base", "wk1=a:20/100,b:10/100", "--abnormal", "wk9", "a:25/100,b:12/100"], 2, "--abnormal names no --base label"),
    ("threshold says how likely each zone is", ["stats.py", "threshold", "40", "0.10", "--expected", "0.05"], 0, "The likely result is 'no call yet'"),
    ("threshold on a sample that can only pass", ["stats.py", "threshold", "20", "0.10"], 0, "decidable       one side only"),
    ("size adds the observation window", ["stats.py", "size", "0.05", "0.08", "--weekly-total", "300", "--observe-days", "7"], 0, "with observation  enrol"),
    ("scorecard: an interval across the floor is at the floor", ["charts.py", "scorecard", '{"periods":["w1","w2"],"groups":[{"name":"O1","rows":[{"code":"K1","name":"Share","role":"guardrail","values":[{"k":20,"n":400},{"k":25,"n":515}],"floor":5,"target":30}]}]}'], 0, 'data-tgt="at_floor"'),
    ("scorecard: the change column compares with the declared base", ["charts.py", "scorecard", '{"periods":["w1","w2","w3"],"base":0,"groups":[{"name":"O1","rows":[{"code":"K1","name":"Count","values":[100,10,130],"floor":50}]}]}'], 0, "compares with the declared base, w1"),
    ("scorecard: a base that is not an earlier period", ["charts.py", "scorecard", '{"periods":["w1","w2"],"base":1,"groups":[{"name":"O1","rows":[{"code":"K1","name":"Count","values":[1,2]}]}]}'], 2, '"base" is the index of an earlier period'),
    ("scorecard: a whole interval below the floor is below", ["charts.py", "scorecard", '{"periods":["w1","w2"],"groups":[{"name":"O1","rows":[{"code":"K1","name":"Share","role":"guardrail","values":[{"k":20,"n":400},{"k":20,"n":1000}],"floor":5,"target":30}]}]}'], 0, 'data-tgt="below"'),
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
    ("funnel step counted in another unit is marked", ["charts.py", "funnel", '{"steps":[{"name":"Visit","value":100,"unit":"devices"},{"name":"Sign-up","value":20,"unit":"users"}]}'], 0, 'data-unit-change="1"'),
    ("funnel steps in one unit are not marked", ["charts.py", "funnel", '{"steps":[{"name":"Cart","value":100,"unit":"users"},{"name":"Order","value":20,"unit":"users"}]}'], 0, '<th scope="row">Order<span class="row-note">Biggest drop-off, 80 lost</span></th>'),
    ("rate on a small sample is hollow and off the line", ["charts.py", "line_ci", '{"label":"CVR","unit":"%","points":[{"x":"W1","k":40,"n":1000},{"x":"W2","k":2,"n":4},{"x":"W3","k":52,"n":1000}]}'], 0, 'class="c-pt weak"'),
    ("a line across a period without usable data is dashed", ["charts.py", "line_ci", '{"label":"CVR","unit":"%","points":[{"x":"W1","k":40,"n":1000},{"x":"W2","k":2,"n":4},{"x":"W3","k":52,"n":1000}]}'], 0, 'class="c-line gap"'),
    ("a point says where its interval sits against the floor", ["charts.py", "line_ci", '{"label":"CVR","unit":"%","points":[{"x":"W1","k":52,"n":1000}],"lines":[{"label":"Floor","value":3,"kind":"floor"}]}'], 0, "the interval is above the Floor of 3%"),
    ("progress with 3 points holds its call", ["charts.py", "pace", '{"unit":"users","points":[{"x":"w1","value":153},{"x":"w2","value":46},{"x":"w3","value":369}],"target":700,"left":4}'], 0, 'data-pace="hold" data-points="3"'),
    ("progress with 8 points makes a call", ["charts.py", "pace", '{"unit":"users","points":[' + ",".join('{"x":"w%d","value":%d}' % (i, v) for i, v in enumerate((100, 110, 118, 131, 140, 152, 160, 171))) + '],"target":220,"left":4}'], 0, 'data-pace="miss" data-points="8"'),
    ("campaign without spend gets no scale or cut call", ["charts.py", "campaigns", '{"reuse":{"floor":10},"rows":[{"name":"A","k":96,"n":420,"cohort":{"k":2,"n":96}},{"name":"B","k":84,"n":380,"cohort":{"k":30,"n":84}}]}'], 0, 'data-spend="none"'),
    ("campaign without spend says so in the cell", ["charts.py", "campaigns", '{"reuse":{"floor":10},"rows":[{"name":"A","k":96,"n":420,"cohort":{"k":2,"n":96}},{"name":"B","k":84,"n":380}]}'], 0, '<span class="cp-none">No per-campaign cohort</span>'),
    ("campaign with spend and a cohort above the floor within the allowed cost scales", ["charts.py", "campaigns", '{"reuse":{"floor":10},"max_cost":25000,"rows":[{"name":"A","k":96,"n":420,"spend":480000,"cohort":{"k":22,"n":96}},{"name":"B","k":84,"n":380,"spend":380000,"cohort":{"k":2,"n":84}}]}'], 0, '<tr data-call="scale">'),
    ("campaign whose reuse interval is below the floor is cut", ["charts.py", "campaigns", '{"reuse":{"floor":10},"max_cost":25000,"rows":[{"name":"A","k":96,"n":420,"spend":480000,"cohort":{"k":22,"n":96}},{"name":"B","k":84,"n":380,"spend":380000,"cohort":{"k":2,"n":84}}]}'], 0, '<tr data-call="cut">'),
    ("a count that spend buys is an increase, not an improvement", ["charts.py", "signals", '{"rows":[{"name":"Visits","neutral":true,"values":[400,410,395,405,400,398,402,700]}]}'], 0, 'data-sense="increase"'),
    ("signals with too little history say so", ["charts.py", "signals", '{"rows":[{"name":"Visits","values":[400,410,395]}]}'], 0, 'data-sig="short"'),
    ("cohort under 30 gets no call", ["charts.py", "cohort", '{"ages":["D7"],"key":"D7","floor":10,"rows":[{"name":"W1","n":12,"k":[1]},{"name":"W2","n":152,"k":[7]}]}'], 0, 'data-call="small"'),
    ("cohort cell with an open window is left empty", ["charts.py", "cohort", '{"ages":["D1","D7"],"key":"D7","floor":10,"rows":[{"name":"W1","n":152,"k":[30,null]}]}'], 0, 'data-call="open"'),
    ("metric tree refuses steps of another cohort", ["charts.py", "tree", '{"nodes":[{"name":"Visits","value":1316},{"name":"Sign-up","k":95,"n":1316},{"name":"Reuse","k":0,"n":45}]}'], 2, "is not the count of the step before it"),
    ("experiment without a rule shows the empty cells", ["charts.py", "portfolio", '{"rows":[{"name":"New creative","state":"overdue"}]}'], 0, 'data-missing="4" data-overdue="1"'),
    ("view switch draws every panel and hides all but the default", ["charts.py", "switch", '{"label":"Level","options":[{"name":"All","kind":"stack","spec":{"parts":[{"name":"a","value":1}]}},{"name":"A","kind":"stack","spec":{"parts":[{"name":"a","value":2}]}}]}'], 0, 'role="tabpanel" aria-labelledby="t-sw1-1" hidden>'),
    ("a synthetic chart says so on its first line", ["charts.py", "stack", '{"synthetic":true,"parts":[{"name":"a","value":1}]}'], 0, '<p class="chart-syn">Synthetic data'),
    ("one signal rule: baseline and judged windows", ["stats.py", "xmr", "--rates", "40/400,44/410,38/395,41/405,43/400,39/398,41/402,60/400,62/405,58/398", "--baseline", "7", "--judge", "3"], 0, "special cause (improvement)"),
    ("a count judged as volume", ["stats.py", "xmr", "100", "104", "98", "101", "103", "99", "101", "160", "--neutral"], 0, "special cause (increase)"),
    ("no assurance while a special cause is in the window", ["stats.py", "xmr", "--rates", "40/400,44/410,38/395,41/405,43/400,39/398,41/402,60/400", "--target", "0.2"], 0, "special cause (improvement)\n"),
    ("assurance of a stable process against its target", ["stats.py", "xmr", "--rates", "40/400,44/410,38/395,41/405,43/400,39/398,41/402,42/400", "--target", "0.2"], 0, "not achievable without changing the process"),
    ("pace under 8 points holds", ["stats.py", "pace", "153", "46", "369", "--target", "700", "--left", "4"], 0, "hold: 3 points"),
    # an empty period keeps its place: 8 values with one gap fit on periods 0..8, so the slope is 10 per period, not 80/7
    ("pace keeps an empty period on the time axis", ["stats.py", "pace", "100", "110", "120", "130", "-", "150", "160", "170", "180", "--target", "240", "--left", "4"], 0, "trend           +10.00 per period"),
    ("funnel with forms shows the trapezoid first", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"forms":true,"steps"')], 0, 'aria-labelledby="t-sw1-0">\n<figure class="chart funnel fv-trap"'),
    ("funnel with forms keeps the bars behind the switch", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"forms":true,"steps"')], 0, 'aria-labelledby="t-sw1-1" hidden>\n<figure class="chart funnel">'),
    ("trapezoid shows the share of the first step and the hover text of the bars", ["charts.py", "funnel", FUNNEL3], 0, 'data-label="vs first step"><span class="ratio"'),
    ("funnel with forms draws the bars and the flow in advance", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"forms":["flow"],"steps"')], 0, 'aria-labelledby="t-sw1-2" hidden>\n<figure class="chart funnel fv-flow"'),
    ("funnel computes its claim from the biggest absolute loss", ["charts.py", "funnel", FUNNEL3], 0, 'data-claim="Visit to Sign-up loses 760, the biggest drop-off"'),
    ("trapezoid width is the count over the largest count", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"form":"trapezoid","steps"')], 0, '<tr class="worst unit-change" data-unit-change="1" data-v="240">'),
    ("trapezoid has no minimum width for a small step", ["charts.py", "funnel", '{"form":"trapezoid","steps":[{"name":"Visit","value":1000},{"name":"Order","value":4}]}'], 0, '<polygon points="49.800,0 50.200,0 50.200,10 49.800,10"/>'),
    ("flow closes a lost stream in an end as wide as its count", ["charts.py", "funnel", '{"form":"flow","steps":[{"name":"Visit","value":1000},{"name":"Order","value":500}]}'], 0, "70H89.00C"),
    ("flow marks a change of unit once and gives the loss as a count, not a share", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"form":"flow","steps"')], 0, '<b>−760</b> · not a share</div>'),
    ("unknown funnel form", ["charts.py", "funnel", FUNNEL3.replace('"steps"', '"form":"pyramid","steps"')], 2, '"form" is one of'),
    ("step change leaves out a step counted in another unit", ["charts.py", "step_change", STEPS5], 0, "Left out: Sign-up screen to Sign-up (the unit differs: devices, users)."),
    ("step change colors a step only when the difference interval excludes 0", ["charts.py", "step_change", STEPS5], 0, '<tr class="st-worse" data-call="worse" data-lo="-27.7'),
    ("step change calls a small move unclear", ["charts.py", "step_change", STEPS5], 0, '<tr class="st-unclear" data-call="unclear"'),
    ("step change on fewer than 30 gets no call", ["charts.py", "step_change", '{"steps":[{"name":"Cart","value":25,"prev":200},{"name":"Order","value":2,"prev":120}]}'], 0, 'data-call="small"'),
    ("step change with no step left to compare", ["charts.py", "step_change", '{"steps":[{"name":"Visit","value":100,"prev":90,"unit":"devices"},{"name":"Sign-up","value":20,"prev":10,"unit":"users"}]}'], 2, "no step is left to compare"),
    ("leavers names the largest state and reads it by its kind", ["charts.py", "leavers", LEAVERS], 0, "The largest group churned after normal use."),
    ("leavers under 30 shows counts without shares", ["charts.py", "leavers", '{"unit":"users","parts":[{"name":"Used","value":12,"kind":"ok"},{"name":"Never used","value":9,"kind":"unused"}]}'], 0, "under 30: no share"),
    ("leavers with an unknown kind", ["charts.py", "leavers", '{"parts":[{"name":"Used","value":12,"kind":"happy"}]}'], 2, '"kind" is one of'),
    ("small funnels leave out a segment under 100 and name it", ["charts.py", "funnel_small", SEGS], 0, "Left out: Tiny 40."),
    ("small funnels say when every segment leaks at the same step", ["charts.py", "funnel_small", SEGS], 0, 'data-claim="All 4 channels lose the most at Visit to Sign-up screen"'),
    ("step table marks a cell only when its interval is clear of the average", ["charts.py", "step_table", SEGS], 0, 'data-mark="down" data-ck="14" data-cn="52"'),
    ("step table leaves a cell on fewer than 30 with its counts only", ["charts.py", "step_table", SEGS], 0, 'data-mark="small" data-ck="8" data-cn="20" title="Social ads B, Used on sign-up day to Saved 2 notes: under 30, so counts only"><span class="dim">8/20</span>'),
    ("step table does not mark a step that changes its unit", ["charts.py", "step_table", SEGS], 0, 'data-mark="unit" data-ck="96" data-cn="230"'),
    ("opportunity counts only a segment clearly above the average", ["charts.py", "opportunity", SEGS], 0, 'data-state="ok" data-extra="58"'),
    ("opportunity does not compute across a change of unit", ["charts.py", "opportunity", SEGS], 0, '<tr data-state="unit">'),
    ("opportunity names no segment when none is clear", ["charts.py", "opportunity", SEGS], 0, '<tr data-state="none">'),
    ("opportunity says it is simple arithmetic", ["charts.py", "opportunity", SEGS], 0, '<p class="note op-simple"><b>Simple arithmetic.</b>'),
    ("opportunity with an outcome that is not a step", ["charts.py", "opportunity", SEGS.replace('"parts"', '"outcome":"Paid","parts"')], 2, '"outcome" is the name of a step after the first'),
    ("stage mix takes steps with their own units", ["charts.py", "stage_mix", SEGS.replace(',{"name":"Tiny","values":[40,6,4,2,1]}', "")], 0, 'data-claim="Non-ad goes from'),
    ("a judged special cause gets a row of its own and a 200px plot", ["charts.py", "signals", SIGNALS], 0, '<div class="sg sg-big" data-metric="D7" data-sig="below" data-sense="concern" data-plot-h="200">'),
    ("a metric inside its limits folds under one line when a signal is shown", ["charts.py", "signals", SIGNALS], 0, '<details class="sg-quiet"><summary>Inside the limits or too little history (1): Use rate</summary>'),
    ("a signal plot writes its limits and its latest value beside it", ["charts.py", "signals", SIGNALS], 0, 'class="last" style="top:'),
    ("a long target date name takes its own row under the progress chart", ["charts.py", "pace", '{"unit":"users","points":[{"x":"Nov 13–19","value":153},{"x":"Nov 20–26","value":46}],"target":700,"left":4,"target_x":"sign-up week of Dec 18–24"}'], 0, '<span class="at-end" style="left:100%;top:21px">sign-up week of Dec 18–24</span>'),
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
    ko = open(YEARS["ko"], encoding="utf-8").read()
    for name, counts, want in (("counts behind a rate do not make a sentence long", ("(1,045/10,100명)", "(980/10,850명)"), False),
                               ("other words in parentheses do", ("(1,045명 가운데 일부)", "(980명 가운데 일부)"), True)):
        said = "이번 주에 가입한 사람의 재방문율은 {}이고 지난주에 가입한 사람의 재방문율은 {}이라 거의 같아요. ".format(*counts)
        with open(path, "w", encoding="utf-8") as f:
            f.write(re.sub(r'(<p class="takeaway">)', lambda m: m.group(1) + said, ko, count=1))
        ok = ("a main text sentence has" in run(path)[1]) is want
        out.append((name, ok, "" if ok else f"{len(said)} characters"))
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
    out.append(("ledger falls back to the folder name and says how to fix it", "project  memo  (from the folder name)" in o and "rename memo" in o, o))
    code, o = L("rename", "memo", "memo-app")
    out.append(("rename moves a project to its new name", code == 0 and "renamed memo to memo-app: 1 decision(s)" in o, o))
    code, o = L("rename", "memo-app", "memo-app")
    out.append(("rename to the same name changes nothing", code == 0 and "Nothing changed" in o, o))
    code, o = L("rename", "memo-app", "Memo-App")
    code2, o2 = L("ls", "--from", plain)
    out.append(("rename that only changes case keeps the ledger", code == 0 and "decision   광고비 증액 여부예요" in o2, o + o2))
    L("rename", "Memo-App", "memo-app")
    code, o = L("ls", "--from", plain)
    out.append(("a renamed project sticks to its folder", "decision   광고비 증액 여부예요" in o, o))
    code, o = L("ls", "--from", os.path.join(repo, "reports"))
    out.append(("ledger keeps the threshold without its label or source link",
                o.count("threshold  In the first week of the rerun") == 1 and "X49" not in o and "광고" not in o, o))
    code, o = L("due", "--from", plain, "--today", "2026-12-21")
    out.append(("due in one project points to other projects", ("nothing due" in o or "no decisions due" in o) and "1 more due in other projects" in o, o))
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
    out.append(("review packet holds the conclusions and the data table", code == 0 and "Verdict: `hold`" in o and "Reason 1:" in o and "## Data table" in o, o[:300]))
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
    out.append(("review done asks for a recount and the senior checklist", code == 1 and "Recompute at least 10 numbers" in o and "senior analyst checklist has no result" in o, o))
    rows = "".join(f"| {i} | 51.8% | python3 -I scripts/stats.py ratio 10850 20950 | 51.79% | yes |\n" for i in range(1, 11))
    items = "".join(f"| {c} | x | y | pass | checked against the data table |\n" for c in "ABCDEFGHIJKL")
    t2 = t2.replace("| # | Number as shown | Command | Output | Match |\n|---|---|---|---|---|\n", "| # | Number as shown | Command | Output | Match |\n|---|---|---|---|---|\n" + rows, 1)
    t2 = re.sub(r"(\| Item \| Check \| Question \| Result \| Evidence \|\n\|---\|---\|---\|---\|---\|\n)(?:\|[^\n]*\n)+", lambda m: m.group(1) + items, t2, count=1)
    with open(pkt, "w", encoding="utf-8") as f:
        f.write(t2)
    code, o = tool(["review.py", "done", pkt])
    out.append(("review done passes when every finding is resolved", code == 0 and "Pass" in o and "blocker 1" in o, o))
    packet = open(pkt, encoding="utf-8").read()
    out.append(("review packet holds the comparisons, the claims and the checklist", all(h in packet for h in ("## Comparisons and bases", "## Claims to audit", "## Plans, tests and owners", "## Provenance", "## Senior analyst checklist", "## Recount")), packet[:200]))
    src_html = os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.en.html")
    tr_dir = os.path.join(tmp, "trace")
    os.makedirs(tr_dir, exist_ok=True)
    tr_html = os.path.join(tr_dir, "2026-12-04-sample-checkout-ab.en.html")
    shutil.copy(os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.data.md"), tr_dir)
    with open(src_html, encoding="utf-8") as f:
        clean_html = f.read()
    with open(tr_html, "w", encoding="utf-8") as f:
        f.write(clean_html)
    code, o = tool(["review.py", "trace", tr_html])
    out.append(("trace passes on the example", code == 0, o))
    with open(tr_html, "w", encoding="utf-8") as f:
        f.write(clean_html.replace("<footer>", '<p><span data-src="1" data-m="rn" class="ratio" data-k="1" data-n="44513">0.0%</span> and 98765 orders</p><footer>', 1))
    code, o = tool(["review.py", "trace", tr_html])
    out.append(("trace lists a pair and a count missing from the data table", code == 1 and "1/44513" in o and "98765" in o, o))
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


def dashboard_cases(tmp):
    """Scorecard status rules, shared event numbers, the event log in the ledger, daily dots by n, and query boxes."""
    import json as _json
    import charts
    from fill import event_section, gather_events, query_box, QUERY
    l10n.use("en")
    out = []
    rate = lambda k, n: {"k": k, "n": n}
    hist = [rate(30, 400), rate(28, 410), rate(35, 420), rate(31, 390), rate(29, 405), rate(33, 415), rate(30, 400), rate(31, 390)]
    spec = {"periods": ["a", "b", "c"], "groups": [{"name": "O", "rows": [
        {"code": "drop", "name": "x", "role": "north_star", "values": hist[-2:] + [rate(12, 400)], "history": hist + [rate(12, 400)], "floor": 5, "target": 15},
        {"code": "steady", "name": "x", "role": "input", "values": hist[-2:] + [rate(32, 400)], "history": hist + [rate(32, 400)], "floor": 5, "target": 15, "target_basis": "OP1 2026"},
        {"code": "short", "name": "x", "values": [rate(95, 1760), rate(118, 2442), rate(110, 2400)], "floor": 10},
        {"code": "small", "name": "x", "values": [rate(2, 43), rate(1, 20), rate(0, 6)], "floor": 10},
        {"code": "count", "name": "x", "unit": "", "values": [46, 60, 90], "floor": 50, "target": 400, "okr": "aspirational"},
        {"code": "ctx", "name": "x", "role": "context", "values": [10, 2, 1], "floor": 5}]}]}
    html_ = charts.scorecard(spec)
    row = lambda code: re.search(rf'sc-code">{code}</span>.*?</tr>', html_, re.S).group(0)
    ok = ('data-sig="below"' in row("drop") and "sc-alert" in row("drop") and 'data-sig="none"' in row("steady")
          and 'data-sig="short"' in row("short") and 'data-tgt="hold"' in row("small") and 'data-tgt="below"' in row("short"))
    out.append(("scorecard signal comes from natural process limits of earlier periods, and too little history says so", ok, ""))
    out.append(("scorecard marks only the bad side red, with a glyph and a word", "▼" in row("drop") and "sc-alert" not in row("steady"), ""))
    out.append(("scorecard draws a bullet graph and says provisional target without a basis", "sc-bullet" in row("steady") and "Provisional target" in row("drop") and "Provisional target" not in row("steady"), ""))
    out.append(("an aspirational key result shows a 0 to 1 score", re.search(r"score 0\.\d\d, aspirational", row("count")) is not None, ""))
    out.append(("context rows sit apart and stay out of the counts", 'class="sc-context"><th scope="row"><span class="sc-code">ctx' in html_ and "2 need explanation" in html_ and "below the floor" in html_, re.search(r'sc-tally">([^<]*)', html_).group(1)))
    out.append(("scorecard shows no percent on a base under 100 (60 to 90)", "+30" in row("count") and "sc-rel" not in row("count"), ""))
    try:
        charts.scorecard({"periods": ["a"], "groups": [{"name": "O", "rows": [{"name": "x", "values": [1], "status": "warn", "why": "x"}]}]})
        out.append(("a hand-set scorecard status is refused (explain in why instead)", False, "no error"))
    except ValueError:
        out.append(("a hand-set scorecard status is refused (explain in why instead)", True, ""))
    raw = ('<script type="application/json" data-events>[{"d":"2026-11-24","label":"Ads start","kind":"campaign"},'
           '{"d":"2026-11-27","label":"Onboarding v2","kind":"deploy"}]</script>'
           '<script type="application/json" data-chart="periods">{"events":[{"d":"2026-11-20","label":"Price change"},{"d":"2026-11-24","label":"ads start"}]}</script>')
    events, errs = gather_events(raw)
    ok = not errs and [(e["no"], e["label"]) for e in events] == [(1, "Price change"), (2, "Ads start"), (3, "Onboarding v2")]
    out.append(("events from the block and charts share one numbered list, without duplicates", ok, str([(e["no"], e["label"]) for e in events])))
    sec = event_section(events)
    graded = event_section([{"d": "2026-11-24", "label": "Ads start", "no": 1, "metrics": ["Sign-up CVR"], "expect": "up", "result": "win", "note": "248 to 318"},
                            {"d": "2026-12-20", "label": "Price", "no": 2, "metrics": ["ARPU"]}, {"d": "2026-12-21", "label": "Outage", "no": 3}])
    ok = "Goal metric and expectation" in graded and "Sign-up CVR: up" in graded and 'data-result="win">Positive impact</span> 248 to 318' in graded and graded.count("Pending review") == 1
    out.append(("the event log shows each attempt's goal metric, expectation and checked result", ok, ""))
    iv = charts.interval({"rows": [{"name": "big", "k": 329, "n": 923, "k2": 234}, {"name": "mid", "k": 34, "n": 361, "k2": 24},
                                   {"name": "low", "k": 33, "n": 490, "k2": 27}, {"name": "tiny", "k": 0, "n": 68}],
                          "compare": "rest", "second": "Activation CVR", "first": "Sign-up CVR"})
    cmp = dict(re.findall(r'<th scope="row">(\w+).*?data-cmp="(\w+)"', iv, re.S))
    fixed = charts.interval({"rows": [{"name": "mid", "k": 34, "n": 361}], "compare": {"k": 150, "n": 1383, "label": "other ads"}})
    ok = (cmp == {"big": "up", "mid": "down", "low": "down", "tiny": "small"} and "3 rows" in iv
          and 'data-cmp="unclear"' in fixed and "other ads" in fixed)
    out.append(("segment rows get higher, lower, unclear or no call against the rest without themselves (Bonferroni)", ok, str(cmp)))
    out.append(("one segment with half the numerator gets a concentration note", "big holds" in iv and 'data-k="329" data-n="396"' in iv, ""))
    out.append(("a second stage draws a hollow dot with its own rate and a key", "c-dot2-in" in iv and 'data-k="234" data-n="923"' in iv and "k-dot2" in iv, ""))
    sm = charts.stage_mix({"steps": ["Visit", "Sign-up"], "parts": [{"name": "A", "values": [30, 20]}, {"name": "B", "values": [70, 5]}]})
    out.append(("stage mix draws one bar per step and gives each part's first and last share", sm.count('<div class="stack">') == 2 and 'data-k="20" data-n="25"' in sm, ""))
    fn = charts.funnel({"steps": [{"name": "Visit", "value": 1000}, {"name": "View", "value": 800}, {"name": "Click", "value": 200}, {"name": "Sign-up", "value": 150}]})
    out.append(("the funnel names its biggest drop-off", re.search(r'<tr class="worst"[^>]*>\s*<th scope="row">Click', fn) is not None and "Biggest drop-off" in fn, ""))
    out.append(("scorecard cells explain themselves on hover (value interval, change interval, limits)", 'title="30/400, 95% CI' in html_ and "computed from the 8 periods before" in html_, ""))
    out.append(("a comparison word explains itself on hover", 'title="Compared with' in iv, ""))
    rule = charts.decision_rule({"metric": "m", "set_on": "2026-11-01", "checks": [
        {"kind": "quality", "name": "srm", "pass": True}, {"kind": "success", "name": "s", "pass": True}, {"kind": "guardrail", "name": "g", "pass": True}]})
    late = charts.decision_rule({"metric": "m", "checks": [{"kind": "success", "name": "s", "pass": True}]})
    bad_q = charts.decision_rule({"metric": "m", "set_on": "2026-11-01", "checks": [{"kind": "quality", "name": "srm", "pass": False}, {"kind": "success", "name": "s", "pass": True}]})
    ok = 'data-derived="good"' in rule and 'data-derived="warn"' in late and 'data-derived="hold"' in bad_q
    out.append(("the decision rule derives ship, conditional (no date) and invalid (quality fail)", ok, ""))
    fn2 = charts.funnel({"steps": [{"name": "A", "value": 1000}, {"name": "B", "value": 300}, {"name": "C", "value": 100}, {"name": "D", "value": 90, "open": True}]})
    out.append(("the biggest drop-off is the largest absolute loss, and an open window is marked", re.search(r'<tr class="worst"[^>]*>\s*<th scope="row">B', fn2) is not None and "700 lost" in fn2 and "Measurement window open" in fn2, ""))
    dl = charts.delta({"rows": [{"name": "p", "a": [480, 10000], "b": [500, 10000]}, {"name": "q", "a": [480, 10000], "b": [560, 10000]}]})
    out.append(("a difference that contains 0 shows what the sample could detect; a borderline p asks for a re-run", "could only detect a difference of" in dl and "re-run to confirm" in dl, ""))
    bh = charts.interval({"rows": [{"name": "a", "k": 300, "n": 1000}, {"name": "b", "k": 200, "n": 1000}, {"name": "c", "k": 10, "n": 200}],
                          "compare": "rest", "correction": "bh", "post_hoc": True})
    ok = "Benjamini-Hochberg" in bh and "hypothesis, not a conclusion" in bh and re.search(r'<th scope="row">c.*?data-cmp="small"', bh, re.S) is not None
    out.append(("segment comparison: BH option, an events floor of 25, post-hoc segments as hypotheses", ok, ""))
    sp = charts.render("spark", {"values": [5, 6, 5, 7, 6, 5, 6, 12], "band": "auto", "sub": "WAU, weekly, people"})
    out.append(("a long spark becomes a line with the natural-limit band; any chart takes a sub line", "sc-band" in sp and "chart-sub" not in sp, ""))
    sub_ = charts.render("interval", {"rows": [{"name": "a", "k": 1, "n": 10}], "sub": "Who, what, when, n"})
    out.append(("a chart sub line states who, what, when and n", '<p class="chart-sub">Who, what, when, n</p>' in sub_, ""))
    out.append(("the event log notes changes within 7 days of each other", "1, 2, 3" in sec and 'id="events"' in sec, ""))
    pts = [{"d": f"2026-11-{i:02d}", "k": 2, "n": 10 if i % 3 == 0 else 60} for i in range(1, 29)]
    day = charts.periods({"label": "x", "unit": "%", "grain": "day", "default": "day", "points": pts,
                          "events": [{"d": "2026-11-10", "label": "Ads start", "no": 4}]})
    ok = "9 days with a denominator under 20" in day and "<b>4</b>" in day
    out.append(("daily line leaves out small-n days, says so, and keeps the shared event number", ok, ""))
    box = QUERY.sub(query_box, '<pre class="query" data-source="wh, t">SELECT a &lt; 1</pre>')
    out.append(("a query becomes a folded box with a copy button", '<details class="query">' in box and "q-copy" in box and "SELECT a &lt; 1" in box, box[:80]))
    from fill import read_first
    card = ('<article class="metric" id="m-a">\n  <div class="metric-head"><h4>A</h4></div>\n  <p class="metric-value">1</p>\n'
            '  <figure class="chart bars"></figure>\n  <p class="metric-read">Reading.</p>\n  <details></details>\n</article>')
    moved = read_first(card)
    ok = moved.index("metric-read") < moved.index("chart bars") and moved.index("metric-value") < moved.index("metric-read") and read_first(moved) == moved
    out.append(("a metric row puts the reading above its chart, once", ok, moved[:120]))
    out.append(("scorecard cells name their column for the stacked layout on narrow cards", 'data-label="c"' in html_ and 'class="sc-signal" data-label="Signal"' in html_, ""))
    worst = charts.render("scorecard", {"periods": ["a", "b"], "groups": [{"name": "O", "rows": [
        {"code": "fine", "name": "x", "values": [rate(40, 400), rate(44, 400)], "floor": 5},
        {"code": "low", "name": "x", "values": [rate(40, 400), rate(8, 400)], "floor": 5}]}]})
    out.append(("inside an objective the row below its floor comes first", 0 < worst.find(">low<") < worst.find(">fine<"), ""))
    framed = charts.render("funnel", {"sub": "Who, what, when", "source": "Warehouse table t", "steps": [{"name": "A", "value": 10}, {"name": "B", "value": 4}]})
    out.append(("a chart frame ends with its source line", '<p class="chart-src"><b>Data</b> Warehouse table t</p>\n</figure>' in framed and framed.index("chart-sub") < framed.index("<table"), ""))
    seg = charts.render("interval", {"compare": "rest", "rows": [{"name": "small", "k": 20, "n": 400}, {"name": "big", "k": 120, "n": 400}, {"name": "mid", "k": 60, "n": 400}]})
    kept = charts.render("interval", {"rows": [{"name": "week1", "k": 20, "n": 400}, {"name": "week2", "k": 120, "n": 400}]})
    out.append(("segment comparison rows are ranked by value; rows without a comparison keep their order", seg.index(">big<") < seg.index(">mid<") < seg.index(">small<") and kept.index(">week1<") < kept.index(">week2<"), ""))
    forest = charts.render("delta", {"rows": [{"name": "clear", "a": [100, 1000], "b": [200, 1000]}, {"name": "unclear", "a": [100, 1000], "b": [104, 1000]}]})
    out.append(("a difference whose interval includes 0 is marked to draw grey", forest.count('class="iv-unclear"') == 1 and forest.index('class="iv-unclear"') > forest.index(">clear<"), ""))
    h = os.path.join(tmp, "ev-home")
    folder = os.path.join(tmp, "ev-proj")
    os.makedirs(folder, exist_ok=True)
    base = ["--home", h]
    tool(["ledger.py", "event", "--from", folder, "--project", "acme/app", "--date", "2026-11-24", "--kind", "campaign",
          "--title", "Ads start", "--metrics", "Sign-up CVR", "--expect", "up", *base])
    _, again = tool(["ledger.py", "event", "--from", folder, "--date", "2026-11-24", "--kind", "campaign", "--title", "ads start", *base])
    _, listed = tool(["ledger.py", "events", "--from", folder, "--json", *base])
    evs = _json.loads(listed)
    _, due = tool(["ledger.py", "due", "--from", folder, "--today", "2026-12-09", *base])
    tool(["ledger.py", "check", evs[0]["id"], "--result", "flat", *base])
    _, due2 = tool(["ledger.py", "due", "--from", folder, "--today", "2026-12-09", *base])
    ok = "already in the log" in again and len(evs) == 1 and "effect is due" in due and "effect is due" not in due2
    out.append(("event log: no duplicates, effect check due after 14 days, cleared by check", ok, f"{again[:40]} / {len(evs)} / {due[:40]}"))
    l10n.use(l10n.DEFAULT)
    return out


def diag_cases(tmp):
    """fill.py renders the ladder: tier labels from the locale, H1..Hn, the hypothesis under test, the date and the next action link.
    The ledger keeps each test, lists it when due and grades it."""
    out = []
    card = ('<h1>t</h1><section id="decision"><div class="panel next"><ol><li><span class="what">a</span></li></ol></div></section>'
            '<article class="metric" id="m-x"><h4>X</h4><div class="diag">'
            '<div class="dg-read" data-call="bad"><p class="dg-norm">n {{r 1/4}}</p><p class="dg-now">c</p></div>'
            '<div class="dg-hyp" id="h-a" data-conf="low"><p class="dg-claim">a</p><p class="dg-for">f</p><p class="dg-against">g</p><p class="dg-split">s</p></div>'
            '<div class="dg-hyp" id="h-b" data-conf="mid"><p class="dg-claim">b</p><p class="dg-for">f</p><p class="dg-against">g</p><p class="dg-split">s</p></div>'
            '<div class="dg-test" data-hyp="h-b" data-by="2026-12-18" data-next="1"><p class="dg-do">d</p><p class="dg-predict">3 or more</p>'
            '<p class="dg-kill">k</p><p class="dg-learn">l</p></div></div></article>')
    src = os.path.join(tmp, "diag.ko.src.html")
    with open(src, "w", encoding="utf-8") as f:
        f.write(card)
    page = os.path.join(tmp, "diag.ko.html")
    code, o = tool(["fill.py", src, "--out", page])
    got = open(page, encoding="utf-8").read() if code == 0 else ""
    want = ["1차 판독", "2차 원인 가설", "3차 검증 액션", '<b class="dg-hno">H2</b>', 'id="h-b" data-conf="mid" data-lead="1"', "H2 검증",
            '<time datetime="2026-12-18">', "실행 항목 1", 'class="ratio"', 'data-status="bad">비정상 패턴']
    missing = [w for w in want if w not in got]
    out.append(("fill.py renders the diagnosis ladder with locale labels, H numbers and the test link", code == 0 and not missing, o + f" missing {missing}"))
    tool(["fill.py", page])
    out.append(("a rendered ladder is left alone on a rebuild", open(page, encoding="utf-8").read().count('class="diag"') == 1, ""))
    with open(src, "w", encoding="utf-8") as f:
        f.write(card.replace('data-hyp="h-b"', 'data-hyp="h-z"'))
    code, o = tool(["fill.py", src, "--out", os.path.join(tmp, "diag2.ko.html")])
    out.append(("fill.py stops on a test that points at no hypothesis", code == 1 and "points at no hypothesis" in o, o))
    h = os.path.join(tmp, "diag-home")
    base = ["--home", h, "--project", "acme/diag"]
    tool(["ledger.py", "add", GOOD, *base])
    _, due = tool(["ledger.py", "due", "--today", "2026-12-13", *base])
    ids = re.findall(r"^(H\d{8}-\d+)  by 2026-12-\d\d", due, re.M)
    out.append(("ledger add keeps each test of the ladders and due lists those past their date", len(ids) >= 3 and "rejected if" in due, due))
    if ids:
        _, g = tool(["ledger.py", "hyp", ids[0], "--result", "refuted", "--note", "x", *base])
        _, due2 = tool(["ledger.py", "due", "--today", "2026-12-13", *base])
        out.append(("ledger hyp grades a test and due drops it", "graded" in g and ids[0] not in due2, g + due2))
    return out


def rebuild_cases(tmp):
    """Running fill.py again on a finished report changes nothing: one role bar, no word joiners inside attributes, no blank lines piling up."""
    path = os.path.join(tmp, "rebuild.ko.html")
    shutil.copy(GOOD, path)
    for _ in range(2):
        tool(["fill.py", path])
    strip = lambda t: re.sub(r' data-src="\d+"', "", t)
    after = open(path, encoding="utf-8").read()
    same = strip(after) == strip(open(GOOD, encoding="utf-8").read())
    rc, _ = run(path, "--strict")
    return [("finished report rebuilt twice is unchanged and passes", same and rc == 0, f"same={same}, exit code {rc}")]


def rule_cases():
    """Build-time rules of fill.py: one value per metric and period, no cause for an overlapping change, next actions written once, contents by group."""
    import fill
    out = []
    l10n.use("en")
    errs = []
    fill.one_value([(10, "scorecard", ("d7", "W1", 0, 45)), (20, "line_ci", ("d7", "W1", 7, 152))], errs)
    out.append(("two charts with two values for one metric and period are refused", len(errs) == 1 and "One metric shows one value per period" in errs[0], str(errs)))
    errs = []
    fill.one_value([(10, "scorecard", ("d7", "W1", 0, 45)), (20, "line_ci", ("d7", "W1", 0, 45)), (30, "bars", ("d7", "W2", 7, 152))], errs)
    out.append(("the same value in two charts passes", not errs, str(errs)))
    ev = [{"d": "2026-11-24", "label": "Ads start", "no": 1, "result": "win", "metrics": ["CVR"]}, {"d": "2026-11-27", "label": "New onboarding", "no": 2}]
    errs = []
    fill.event_section(ev, errors=errs)
    out.append(("a change with another within 7 days cannot be marked as worked", len(errs) == 1 and "Record the result as unknown" in errs[0], str(errs)))
    errs = []
    html_ = fill.event_section([dict(ev[0], result="unknown", before=[40, 1000], after=[60, 1000]), ev[1]], errors=errs)
    out.append(("before and after counts show the move without a cause word", not errs and 'data-moved="up"' in html_ and 'data-overlap="1"' in html_, html_[:200]))
    bare = fill.event_section([ev[1]], bare=True)
    out.append(("an event block inside the author's section becomes the table only", bare.startswith('<div class="table-wrap">') and "<section" not in bare, bare[:80]))
    metrics = {"d7": {"id": "d7", "name": "D7 retention", "floor": 10, "target": 20}}
    spec = fill.apply_metrics("line_ci", {"metric": "d7", "unit": "%", "points": []}, metrics)
    out.append(("a chart takes its name and baselines from the metric dictionary", spec["label"] == "D7 retention" and [x["value"] for x in spec["lines"]] == [10, 20], str(spec)))
    try:
        fill.apply_metrics("scorecard", {"groups": [{"rows": [{"metric": "d7", "name": "Reuse", "values": []}]}]}, metrics)
        ok = False
    except fill.Bad as e:
        ok = "One metric keeps one name" in str(e)
    out.append(("a second name for a metric of the dictionary is refused", ok, ""))
    try:
        fill.apply_metrics("line_ci", {"metric": "nope", "points": []}, metrics)
        ok = False
    except fill.Bad as e:
        ok = "is not in the metric dictionary" in str(e)
    out.append(("a chart metric missing from the dictionary is refused", ok, ""))
    body = ('<main><section id="verdict" class="verdict"><p class="badge" data-status="hold">No call</p><p class="verdict-line">Wait.</p></section>'
            '<section id="decision"><div class="panel next"><ol><li><span class="what">Get spend</span><span class="meta"><span>Owner <b>Ana</b></span><span>Due <b>Dec 10</b></span><span>Done when <b>x</b></span></span></li></ol></div></section>\n'
            '<nav class="jump"><a href="#traps">Caveats</a><a href="#funnel">Funnel</a></nav>\n'
            '<section id="traps" class="block"><h2>Caveats</h2></section>'
            '<section id="funnel" class="block"><h2>Funnel</h2><dl class="sowhat"><div class="sw-judge"><dd><p class="sw-call"><span class="badge" data-status="warn">Leak</span></p></dd></div>'
            '<div class="sw-act"><dd data-next="1">Review on Dec 10</dd></div></dl></section></main>')
    errs = []
    linked = fill.link_actions(body, errs)
    out.append(("a section's action takes its text, owner and due date from the decision panel",
                not errs and '<a class="sw-ref" href="#decision">Next action 1</a><span class="what">Get spend</span>' in linked and "<span>Due <b>Dec 10</b></span></p>" in linked, linked[-300:]))
    out.append(("linking the same action twice changes nothing", fill.link_actions(linked, []) == linked, ""))
    errs = []
    fill.link_actions(body.replace('data-next="1"', 'data-next="3"'), errs)
    out.append(("a link to a next action that does not exist is refused", len(errs) == 1 and "has 1 next actions" in errs[0], str(errs)))
    nav = fill.question_nav(linked)
    out.append(("contents are grouped into the four groups, in their order, whatever the order of the links",
                '<span class="jump-q">Diagnosis</span><a href="#funnel">Funnel<i class="q-chip" data-status="warn"><span class="q-chip-t">Leak</span></i></a>'
                '<span class="jump-q">Recommendations</span><a href="#decision">Decision and action items</a><span class="jump-q">Methodology and caveats</span><a href="#traps">Caveats</a></nav>' in nav, nav[:600]))
    out.append(("sections get their group from the id", '<section id="funnel" class="block" data-q="why">' in nav and '<section id="traps" class="block" data-q="trust">' in nav, ""))
    out.append(("the rail carries the verdict and the same groups", '<nav class="rail" id="rail"' in nav and '<span class="rail-vline">Wait.</span>' in nav and nav.count('class="rail-q"') == 3, ""))
    out.append(("building the contents twice changes nothing", fill.question_nav(nav) == nav, ""))
    out.append(("a long state word stays out of the menu, a Latin word may be longer than a Korean one",
                fill.chip_fits("Short of target") and not fill.chip_fits("효과를 가릴 수 없는 상태예요요요") and not fill.chip_fits("A state word that is far too long"), ""))
    l10n.use(l10n.DEFAULT)
    return out


def time_chart_cases():
    """What every chart over time shares (visual.md, "Charts over time"): a numbered value axis, one hover and focus column per period
    with the period, the value and its baselines on separate lines, one Tab stop per chart, and a key for every mark."""
    import charts
    out = []
    l10n.use("en")
    cols = lambda h: re.findall(r'<span class="c-hit" tabindex="(-?\d)" style="[^"]*" title="([^"]*)"', h)
    wk = ["W%d" % i for i in range(1, 11)]
    lc = charts.line_ci({"label": "CVR", "unit": "%", "points": [{"x": "W1", "k": 40, "n": 1000}, {"x": "W2", "value": None, "note": "outage"}, {"x": "W3", "k": 52, "n": 1000}],
                         "lines": [{"label": "Floor", "value": 2, "kind": "floor"}]})
    c = cols(lc)
    out.append(("a line chart has one hover column per period, the empty period included", len(c) == 3 and c[1][1] == "W2&#10;outage", str(c)))
    out.append(("a hover column reads period, value with k/n, interval and baseline on separate lines",
                c[0][1].startswith("W1&#10;4.0% (40/1,000)&#10;95% CI ") and c[0][1].endswith("&#10;the interval is above the Floor of 2%"), c[0][1] if c else ""))
    out.append(("a chart takes one Tab stop, on its latest period", [t for t, _ in c] == ["-1", "-1", "0"], str([t for t, _ in c])))
    ticks = re.findall(r'<span class="c-yt" style="top:[\d.]+px" data-ref="axis">([^<]*)</span>', lc)
    out.append(("a line chart numbers its value axis with three to five round ticks", 3 <= len(ticks) <= 5 and lc.count('class="c-grid"') == len(ticks) and all(t.endswith("%") for t in ticks), str(ticks)))
    few = charts.bars({"unit": "users", "points": [{"x": w, "value": v} for w, v in zip(wk, (41, 145, 214))]})
    many = charts.bars({"unit": "users", "points": [{"x": w, "value": v} for w, v in zip(wk, (380, 395, 372, 410, 392, 421, 399, 410, 430, 520))],
                        "lines": [{"label": "Floor", "value": 450, "kind": "floor"}]})
    ticks = re.findall(r'<span class="c-yt"[^>]*>([^<]*)</span>', many)
    out.append(("bars that all carry their number get no axis; bars that do not get one, with the unit on the top tick",
                "c-yt" not in few and ticks[0] == "0" and ticks[-1].endswith(" users") and not ticks[1].endswith("users"), str(ticks)))
    c = cols(many)
    out.append(("a bar column says its value and where it sits against the floor", len(c) == 10 and c[0][1] == "W1&#10;380 users&#10;below the Floor of 450"
                and c[-1][1] == "W10&#10;520 users&#10;above the Floor of 450", c[0][1] if c else ""))
    for n_, lo, hi in ((1, 0.0, 583.2), (2, 3.83, 5.6), (3, 7.0, 21.5), (4, 2372.0, 3415.0), (5, 0.0, 0.9)):
        tv, _ = charts.y_ticks(lo, hi)
        out.append((f"value axis ticks are round and three to five ({lo} to {hi})", 3 <= len(tv) <= 5 and lo <= tv[0] and tv[-1] <= hi, str(tv)))
    sg = charts.signals({"x": wk, "rows": [{"name": "CVR", "pairs": [[240, 3100], [251, 3180], [6, 21], [262, 3200], [249, 3050], [255, 3090], [270, 3150], [250, 3200], [244, 3050], [408, 2400]]},
                                            {"name": "Visits", "values": [3100, 3180, 3050, 3200, 3090, 3150, 3120, 3200, 3050, None], "unit": "devices", "neutral": True}]})
    c = cols(sg)
    out.append(("every period of a signal chart is a hover column: judged, weak and empty alike",
                len(c) == 20 and "W10&#10;17.0% (408/2,400)&#10;above the usual range (" in c[9][1] and c[9][1].endswith("&#10;judged")
                and c[2][1] == "W3&#10;28.6% (6/21)&#10;under 30, left out of the line and the limits" and c[19][1] == "W10&#10;No value", c[9][1] if c else ""))
    out.append(("a signal grid names its marks once, above the plots", sg.count('class="sg-key"') == 1 and all(k in sg for k in ('class="k-band"', 'class="k-center"', 'class="k-judge"', 'class="k-weak"'))
                and sg.index('class="sg-key"') < sg.index('class="sg '), ""))
    ticks = [re.findall(r'data-ref="axis">([^<]*)</span>', m) for m in re.findall(r'<div class="sg-yl"[^>]*>(.*?)</div>', sg)]
    out.append(("a signal chart numbers its value axis with three to five ticks", len(ticks) == 2 and all(3 <= len(t) <= 5 for t in ticks) and ticks[0][0].endswith("%"), str(ticks)))
    out.append(("the judged window covers the judged periods only, not an empty period after them",
                re.search(r'<rect class="sg-judge" x="80.00" y="0" width="10.00"', sg.split('data-metric="Visits"')[1]) is not None, ""))
    rate = lambda k, n: {"k": k, "n": n}
    hist = [rate(30, 400), rate(28, 410), rate(35, 420), rate(31, 390), rate(29, 405), rate(33, 415), rate(30, 400), rate(31, 390), rate(12, 400)]
    sc = charts.scorecard({"periods": ["a", "b", "c"], "groups": [{"name": "O", "rows": [{"code": "drop", "name": "x", "values": hist[-3:], "history": hist, "floor": 5, "target": 15}]}]})
    c = cols(sc)
    out.append(("a scorecard trend point names its period, gives k/n and says where it sits against its limits",
                len(c) == 9 and c[0][1].startswith("8 periods ago&#10;7.5% (30/400)&#10;inside the usual range (") and c[7][1].startswith("b&#10;")
                and c[8][1].startswith("c&#10;3.0% (12/400)&#10;below the usual range ("), str([x[1] for x in c[:1] + c[-1:]])))
    out.append(("the trend cell says what the band is and how to read a point", 'title="Last 9 periods. The grey band is the usual range' in sc and 'width="132" height="36"' in sc, ""))
    pc_ = charts.pace({"unit": "%", "target": 20, "left": 4, "target_x": "Dec 24", "points": [{"x": w, "k": k, "n": 250} for w, k in zip(wk, (38, 44, 40, 37, 43, 39, None, 40, 30))]})
    c = cols(pc_)
    out.append(("a progress chart answers on every period: measured, empty, still to come and the target date",
                len(c) == 13 and c[8][1] == "W9&#10;12.0% (30/250)&#10;8.0 pp below the target of 20%" and c[6][1] == "W7&#10;No value"
                and c[9][1] == "Period 1 of the 4 left&#10;14.0% needed to reach the target" and c[12][1].startswith("Dec 24&#10;Target 20%&#10;Trend forecast "), str([x[1] for x in c[6:]])))
    out.append(("a progress chart bridges an empty period with a dotted line and names every mark in its key",
                'class="c-line gap"' in pc_ and all(k in pc_ for k in ('class="k-need"', 'class="k-gap"', 'class="k-prev"', 'class="k-fcband"')) and "c-yt" in pc_
                and 'class="c-reflabel fc"' in pc_ and "The vertical axis starts at" in pc_, ""))
    import datetime as dt
    days = [{"d": (dt.date(2026, 1, 1) + dt.timedelta(days=i)).isoformat(), "v": 100 + i % 7} for i in range(120)]
    pd_ = charts.periods({"label": "Orders", "unit": "orders", "grain": "day", "default": "day", "points": days, "events": [{"d": "2026-02-10", "label": "Launch"}], "id": "t"})
    day = re.search(r'<div class="line-body".*?</details>', pd_, re.S).group(0)
    c = cols(day)
    out.append(("a daily line has a column per day with the weekday, both values and the event", len(c) == 120 and c[40][1].startswith("2/10 (Tue)&#10;Daily value ")
                and c[40][1].endswith("&#10;1 Launch") and [t for t, _ in c].count("0") == 1, c[40][1] if len(c) > 40 else str(len(c))))
    out.append(("a daily line numbers its value axis and ticks its months", "c-yt" in day and day.count('class="c-xtick"') == 3 and 'class="line-months"' in day and "k-event" in day, ""))
    return out


def form_cases():
    """What the drop-off and segment charts must not do, and what fill.py does around them: a quiet grid is not folded when nothing signals,
    "fold": false keeps every plot open, every language draws every new kind, a data block is shared by name, a title is filled from its chart."""
    import charts
    import fill
    out = []
    l10n.use("en")
    quiet = {"rows": [{"name": "Use rate", "pairs": [[168, 240], [178, 251], [163, 236], [176, 249], [170, 244], [181, 255], [172, 248], [180, 256]]}]}
    made = charts.render("signals", quiet)
    out.append(("signals with no signal keep their plots open", "sg-quiet" not in made and 'class="sg sg-mid"' in made, made[:200]))
    made = charts.render("signals", dict(json.loads(SIGNALS), fold=False))
    out.append(('signals with "fold": false keep every plot open', "sg-quiet" not in made and made.count('class="sg sg-') == 2, ""))
    flow = charts.render("funnel", dict(json.loads(FUNNEL3), form="flow"))
    out.append(("flow says a unit changes once, not on the step and on the loss", flow.count("counted in users from here") == 1 and "unit changes" not in flow.split("<details")[0], ""))
    out.append(("flow keeps red for the biggest loss only", flow.count('class="fv-fall worst"') == 1 and flow.count('class="fv-fall"') == 1, ""))
    segs = json.loads(SEGS)
    specs = {"funnel": dict(json.loads(FUNNEL3), forms=True), "step_change": json.loads(STEPS5), "leavers": json.loads(LEAVERS),
             "funnel_small": segs, "step_table": segs, "opportunity": segs}
    for code in sorted(l10n.available()):
        l10n.use(code)
        try:
            made = "".join(charts.render(k, json.loads(json.dumps(v))) for k, v in specs.items())
            ok, why = made.count("data-claim=") == len(specs) and "charts." not in re.sub(r'data-chart="[^"]*"', "", made), "a claim or a text key is missing"
        except Exception as e:  # noqa: BLE001
            ok, why = False, repr(e)
        out.append((f"drop-off and segment charts render with their claims ({code})", ok, "" if ok else why))
    l10n.use("en")
    sets = {"seg": {"steps": ["a", "b"], "parts": [{"name": "x", "values": [1, 1]}]}}
    spec = fill.with_set({"from": "seg", "label": "L"}, sets)
    out.append(("a chart spec takes a named data block and adds its own fields", spec["label"] == "L" and spec["steps"] == ["a", "b"] and "from" not in spec, str(spec)))
    try:
        fill.with_set({"from": "nope"}, sets)
        ok = False
    except fill.Bad as e:
        ok = "names no data block" in str(e)
    out.append(("a chart spec naming a missing data block is refused", ok, ""))
    card = '<div class="card"><h3 data-claim></h3>' + charts.render("funnel", json.loads(FUNNEL3)) + "</div></section>"
    errs = []
    filled = fill.fill_claims(card, errs)
    out.append(("an empty title takes the claim its chart computed", not errs and '<h3 data-claim="1">Visit to Sign-up loses 760, the biggest drop-off</h3>' in filled, filled[:160]))
    out.append(("filling a title twice changes nothing", fill.fill_claims(filled, []) == filled, ""))
    errs = []
    fill.fill_claims('<div class="card"><h3 data-claim></h3><figure class="chart bars"></figure></div></section>', errs)
    out.append(("an empty title above a chart without a claim is refused", len(errs) == 1 and "computes a claim" in errs[0], str(errs)))
    l10n.use(l10n.DEFAULT)
    return out


def tool(args):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, args[0]), *args[1:]], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def run(path, *flags):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check"), path, *flags], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


# (name, language, body, expected output). Each output must also come back unchanged when split again.
SENTENCES = [
    ("ko: sentences split at 요. and 다. with a space", "ko", "<p>하나예요. 둘이다. 셋이에요?</p>",
     '<p><span class="snt">하나예요.</span> <span class="snt">둘이다.</span> <span class="snt">셋이에요?</span></p>'),
    ("ko: a citation after the last sentence stays with it", "ko", '<p>하나예요. 둘이에요(가정). <a class="src">D1</a></p>',
     '<p><span class="snt">하나예요.</span> <span class="snt">둘이에요(가정). <a class="src">D1</a></span></p>'),
    ("en: abbreviations and decimals do not end a sentence", "en", "<p>It rose, e.g. in Search, 1.5 times vs. last week. It held.</p>",
     '<p><span class="snt">It rose, e.g. in Search, 1.5 times vs. last week.</span> <span class="snt">It held.</span></p>'),
    ("de: z. B. and an ordinal do not end a sentence", "de", "<p>Das gilt z. B. am 3. Dezember. Danach steigt es.</p>",
     '<p><span class="snt">Das gilt z. B. am 3. Dezember.</span> <span class="snt">Danach steigt es.</span></p>'),
    ("ja: sentences split at 。 without a space", "ja", "<p>登録は増えました。継続率は下がりました。</p>",
     '<p><span class="snt">登録は増えました。</span><span class="snt">継続率は下がりました。</span></p>'),
    ("a sentence end inside an inline element does not split", "en", "<p>We test <b>it. Really</b> now. Next week.</p>",
     '<p><span class="snt">We test <b>it. Really</b> now.</span> <span class="snt">Next week.</span></p>'),
    ("one sentence, headings and number cells stay as they are", "ko", '<p>하나예요.</p><h3>제목이에요. 둘.</h3><td class="num">1. 2. 3</td>',
     '<p>하나예요.</p><h3>제목이에요. 둘.</h3><td class="num">1. 2. 3</td>'),
    ("a list item splits inside its span.what, not around it", "ko", '<li><span class="what">하나예요. 둘이에요.</span><span class="meta">x</span></li>',
     '<li><span class="what"><span class="snt">하나예요.</span> <span class="snt">둘이에요.</span></span><span class="meta">x</span></li>'),
]


def sentence_cases():
    out = []
    for name, lang, src, want in SENTENCES:
        got = split_sentences(src, lang)
        out.append(("sentence split, " + name, got == want and split_sentences(got, lang) == got, got))
    return out


def lean_cases(tmp):
    """What keeps a report and its author's reading short: the size of the answer, folded sources, one chart entry at a time, and the A/B reading tools."""
    from fill import FULL_ONLY, fold_sources, is_brief, skeleton
    import charts
    out = []
    md = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    desc = re.search(r"^description: (.*)$", md, re.M).group(1)
    out.append(("the skill description fits the 1,024 character limit", len(desc) <= 1024, str(len(desc))))
    l10n.use("en")
    full, brief = skeleton(), skeleton(True)
    ids = lambda t: set(re.findall(r'<section id="(\w+)"', t))
    out.append(("the brief skeleton drops only the optional sections", ids(full) - ids(brief) == set(FULL_ONLY) and is_brief(brief) and not is_brief(full), str(ids(full) - ids(brief))))
    links = set(re.findall(r'href="#(\w+)"', brief[brief.index('<nav class="jump"'):brief.index("</nav>")]))
    out.append(("the brief skeleton links to no dropped section", links <= ids(brief), str(links - ids(brief))))
    src = '<section id="sources"><h2>References</h2><div class="table-wrap"><table class="sources"><tbody><tr id="src-X04"><td>a</td></tr><tr id="src-X16"><td>b</td></tr></tbody></table></div></section>'
    once = fold_sources(src)
    out.append(("the sources fold into one box with their count", "<details" in once and "Show 2 sources" in once and fold_sources(once) == once, once[:200]))
    from fill import fold_brief
    back = ('<section id="traps" class="block" data-q="trust">\n <h2>Caveats</h2>\n <p class="takeaway">Clicks do not decide this.</p>\n <div class="traps">one</div>\n</section>' + once.replace("<section", '<section class="block"')
            + '<div class="diag" data-dg="1"><div class="dg-hyp" data-lead="1"><p><b class="dg-hno">H2</b> <span class="dg-ctext">Two pushes a day</span><span class="dg-conf">x</span></p></div></div>')
    shut = fold_brief(back)
    out.append(("a brief closes its back sections and keeps each claim on the line", '<summary><h2>Caveats</h2> <span class="takeaway">Clicks do not decide this.</span></summary>' in shut
                and shut.count('class="back-box"') == 2 and "sources-box" not in shut and 'id="src-X16"' in shut, shut[:300]))
    out.append(("a brief closes the ladder to its leading cause", "</b> Under test H2: Two pushes a day</summary>" in shut and shut.count("<div") == back.count("<div"), shut[-300:]))
    out.append(("closing a brief twice changes nothing", fold_brief(shut) == shut, ""))
    from fill import brief_sources
    cited = '<main data-size="brief">\n<nav class="jump">\n <a href="#traps">x</a>\n</nav>\n<p>{{src X17 X26}}</p><!-- {{src M24}} -->\n</main>'
    built = brief_sources(cited)
    out.append(("a brief that cites a rule gets its references", "{{cite X17 X26}}" in built and 'href="#sources"' in built and built.count("\n") == cited.count("\n"), built[-300:]))
    out.append(("a brief that cites none gets none", brief_sources(cited.replace("{{src X17 X26}}", "")).count("sources") == 0 and "{{cite" not in brief, ""))
    both = charts.delta({"sides": ["A", "B"], "rows": [{"name": "Return", "a": [2373, 7585], "b": [2440, 7623]}], "decimals": 2})
    out.append(("the delta chart shows both sides", 'data-k="2373" data-n="7585"' in both and 'data-k="2440" data-n="7623"' in both, both[:300]))
    # A brief carries charts, not a second set of its key numbers
    page = os.path.join(tmp, "nocards.en.html")
    good = open(os.path.join(ROOT, "examples", "2026-12-04-sample-checkout-ab.en.html"), encoding="utf-8").read().replace("<main", '<main data-size="brief"', 1)
    bare = re.sub(r'(<section id="metrics".*?</section>)', lambda m: re.sub(r'<article class="metric".*?</article>', "", m.group(1), flags=re.S), good, count=1, flags=re.S)
    none = re.sub(r'(<section id="metrics"[^>]*>).*?</section>', r'\1<h2>Metrics</h2><p class="takeaway">None.</p></section>', good, count=1, flags=re.S)
    for name, text, hit in (("a brief may leave out metric cards", bare, False), ("a brief without a chart fails", none, True)):
        with open(page, "w", encoding="utf-8") as f:
            f.write(text)
        said = run(page)[1]
        out.append((name, ("needs at least one chart" in said) == hit and "metric cards (.metric" not in said, said[-300:]))
    planned = lambda t: re.search(l10n.load()["check"]["planned_test"], t, re.I) is not None
    out.append(("a test still to come may be called a test", planned("Run an A/B test before the rollout") and not planned("The A/B test shows ads win"), ""))
    goal = charts.delta({"rows": [{"name": "Return", "a": [2373, 7585], "b": [2440, 7623], "goal": 2}], "decimals": 2})
    out.append(("a goal row reads its interval against the goal and keeps the MDE in the tooltip", "may fall short of what is worth it or pass it" in goal and goal.count("2.13") == 2, goal[-400:]))
    doc = open(os.path.join(ROOT, "references", "charts.md"), encoding="utf-8").read()
    for kind, spec in [(b.split("\n", 1)[0].strip(), m.group(1)) for b in re.split(r"(?m)^## ", doc)[1:] for m in [re.search(r"```json\n(.*?)```", b, re.S)] if m]:
        if not hasattr(charts, kind):
            continue
        code, text = tool(["charts.py", kind, spec])
        out.append((f"the {kind} example of references/charts.md draws", code == 0 and "<figure" in text, text[-160:]))
    code, text = tool(["charts.py", "help", "funnel"])
    out.append(("charts.py help prints one entry", code == 0 and text.count("\n## ") + text.startswith("## ") == 1, text[:80]))
    code, text = tool(["charts.py", "help", "nosuch"])
    out.append(("charts.py help names the kinds for an unknown one", code == 2 and "funnel" in text, text[:80]))
    spec = {"label": "x", "rows": [{"name": "CVR", "a": [38, 1240], "b": [47, 1180]}], "decimals": 2}
    mde = float(re.search(r"MDE up\s+\+([\d.]+)", tool(["stats.py", "mde", str(38 / 1240), "1209"])[1]).group(1))
    drawn = charts.delta(spec)
    out.append(("the delta chart and stats.py mde give one MDE", f"±{mde:.2f}" in drawn, f"{mde} not in chart"))
    out.append(("a before and after delta is not an A/B chart", "over-time" in charts.delta({**spec, "design": "periods"}) and "over-time" not in drawn, ""))
    rule = {"metric": "CVR", "set_on": "2026-12-04", "running_until": "Dec 20", "checks": [{"kind": "quality", "name": "SRM", "pass": True}, {"kind": "success", "name": "CVR +10% or more", "pass": None}]}
    fig = charts.decision_rule(rule)
    out.append(("a running test holds until its planned date", 'data-derived="hold"' in fig and "still running" in fig and "Dec 20" in fig and '<span data-ref="param">+10%</span>' in fig, fig[-300:]))
    stop = charts.decision_rule({**rule, "checks": rule["checks"] + [{"kind": "deterioration", "name": "Refunds", "pass": False}]})
    out.append(("harm stops a running test", 'data-derived="bad"' in stop, stop[-200:]))
    import review
    got = review._spell("61만 5,000원에서 90만 원, 1억 2,000만 원")
    out.append(("Korean ten thousands are read as one number", got == "615,000원에서 900,000 원, 120,000,000 원", got))
    ko = os.path.join(tmp, "over.html")
    for name, text, hit in (("a number over a goal is not a banned phrase", "1명당 8,858원으로 8,000원을 넘어요.", False), ("the figurative phrase is still banned", "단순한 분석을 넘어 통찰을 줘요.", True)):
        with open(ko, "w", encoding="utf-8") as f:
            f.write(f'<html lang="ko"><body><main><p>{text}</p></main></body></html>')
        said = run(ko)[1]
        out.append((name, ("banned word" in said) == hit, said[-200:]))
    l10n.use("en")
    return out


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
        broken = ([(*c, (), good) for c in CASES] + [(*c, ("--strict",), good) for c in WARNS]
                  + [(*c, ("--strict", "--against=" + GOOD), good) for c in AGAINST]
                  + [(*c, ("--strict",), ab) for c in AB_WARNS]
                  + [(*c, (), year) for c in YEAR_CASES]
                  + [(*c, ("--strict",), year) for c in YEAR_WARNS])

        def caught(job):
            i, (name, mutate, expect, flags, base) = job
            text = mutate(base)
            if text == base:
                return False, f"- [skipped] {name}: found nothing to change in the example"
            folder = os.path.join(tmp, f"case{i}")
            os.mkdir(folder)
            path = os.path.join(folder, "2026-12-04-case.html")  # dated like the examples, for the date rules
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            code, out = run(path, *flags)
            if code == 1 and expect in out:
                return True, f"- [caught] {name}"
            return False, f"- [missed] {name}: exit code {code}, expected '{expect}'"

        # Each case is its own checker process, so they run side by side
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) - 2)) as pool:
            for ok, line in pool.map(caught, enumerate(broken)):
                print(line)
                bad += 0 if ok else 1
        lang_cases += banned_cases(good, tmp)
        lang_cases += cjk_cases(tmp)
        lang_cases += term_cases(tmp)
        lang_cases += locale_cases() + guardrail_cases(tmp) + particle_cases(tmp) + doc_cases()
        lang_cases += ledger_cases(tmp) + ja_adverb_cases(tmp) + rebuild_cases(tmp) + dashboard_cases(tmp) + diag_cases(tmp)
        lang_cases += lean_cases(tmp)
        lang_cases += rule_cases() + form_cases() + time_chart_cases() + sentence_cases()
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
