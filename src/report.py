"""Render the offline report from the published tables."""

from pathlib import Path
import csv
import re
from html import escape

root = Path(__file__).resolve().parents[1]
out = root / "report"
out.mkdir(exist_ok=True)


def read(name):
    with (root / "data" / f"{name}.csv").open(encoding="utf-8") as f:
        return list(csv.reader(f))


def highlight(value):
    def mark(match):
        text = match.group()
        return f'<span class="over">{text}</span>' if float(text[:-1]) > 100 else text

    return re.sub(r"\d+(?:\.\d+)?%", mark, escape(value))


def table(name):
    head, *rows = read(name)

    def row(values):
        cells = "".join(
            f'<td data-label="{escape(label)}"><span>{highlight(value)}</span></td>'
            for label, value in zip(head[1:], values[1:], strict=True)
        )
        return f'<tr><th scope="row">{escape(values[0])}</th>{cells}</tr>'

    headers = "".join(f'<th scope="col">{escape(label)}</th>' for label in head)
    return (
        f'<table class="{name}"><thead><tr>{headers}</tr></thead><tbody>'
        + "".join(row(values) for values in rows)
        + f'</tbody></table><a href="../data/{name}.csv">Download CSV</a>'
    )


rolling = read("rolling")[1:]
description = f"The four-company ratio rose every window from {rolling[0][1]} to {rolling[-1][1]}."
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 344" role="img" aria-label="{description}">',
    '<title>Four-company capex divided by operating cash flow, trailing four quarters</title>',
    '<rect width="460" height="344" fill="#060608"/>',
    '<g font-family="system-ui, sans-serif" font-size="17" fill="#e6e8ee">',
]
for n in (0, 50, 100):
    x = 84 + 3 * n
    stroke = "#aeb3be" if n == 100 else "#343844"
    svg.append(
        f'<path d="M{x} 34 V334" stroke="{stroke}"/>'
        f'<text x="{x}" y="23" text-anchor="middle">{n}%</text>'
    )
for i, (window, ratio, *_) in enumerate(rolling):
    y = 48 + i * 34
    width = float(ratio[:-1]) * 3
    color = "#68aaff" if i == len(rolling) - 1 else "#e6e8ee"
    svg.append(
        f'<rect x="84" y="{y-10}" width="{width:g}" height="20" fill="#b3b7c1"/>'
        f'<g fill="{color}"><text x="453" y="{y+6}" text-anchor="end">{ratio}</text>'
        f'<text x="6" y="{y+6}">{window[-6:]}</text></g>'
    )
svg.append("</g></svg>")
chart = "\n".join(svg)
(out / "trend.svg").write_text(chart, encoding="utf-8")
r = read("summary")[5]
page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Who covered capital spending?</title>
<style>
*{{box-sizing:border-box}}
body{{margin:auto;padding:clamp(16px,4vw,56px);max-width:1280px;background:#060608;color:#b9bdc8;font:16px/1.6 system-ui,sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}}
header{{position:relative;border-top:1px solid #619ee8;padding-top:14px;font-size:12px;letter-spacing:.08em}}
header:before,header:after{{content:"";position:absolute;left:0;top:-5px;width:9px;height:9px;border-radius:50%;background:#68aaff}}
header:after{{left:auto;right:0;background:#f3f4f8}}
h1,h2{{color:#f1f2f6;letter-spacing:-.035em;line-height:1.12;font-weight:550;margin:0 0 .55em}}
h1{{font-size:clamp(2.1rem,5vw,4.4rem)}}
h2{{font-size:clamp(1.45rem,3vw,2rem);border-top:1px solid #343844;margin-top:48px;padding-top:28px}}
p{{max-width:76ch;margin:1em 0}}
article{{margin-top:clamp(32px,5vw,72px)}}
article h2{{font-size:1.28rem;letter-spacing:-.01em}}
section p{{font-size:.94rem}}
svg{{display:block;width:100%;max-width:600px;margin:auto}}
a,strong{{color:#74b2ff}}
.over{{color:#ff6258}}
a{{font-size:.88rem;text-underline-offset:4px}}
table{{overflow-wrap:normal;width:100%;border-collapse:collapse;margin:24px 0 10px;text-align:right;font-size:.9rem;line-height:1.45;color:#e6e8ee}}
td,th{{border-bottom:1px solid #292c35;padding:14px 9px}}
th{{font-weight:550}}
th:first-child{{text-align:left}}
thead{{background:#151e2e;color:#c1d7f4;font-size:.82rem;vertical-align:bottom}}
tbody tr:hover{{background:#11151d}}
.summary tbody tr:nth-child(5){{background:#111b29}}
footer{{margin:48px 0 16px;border-top:1px solid #619ee8;padding-top:20px;font-size:.9rem}}
@media(min-width:960px){{
 article{{display:grid;grid-template-columns: .95fr 1fr;gap:6%;align-items:center}}
 article h2{{border:0;padding:0;margin:0}}
 article div p{{font-size:1.15rem}}
}}
@media(max-width:1050px){{
 table,tbody,tr,th,td{{display:block;overflow-wrap:anywhere}}
 thead{{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}}
 tbody{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:18px}}
 tbody th{{background:#151e2e;color:#dceaff}}
 td,tbody th{{padding:9px 10px}}
 td{{gap:12px;display:grid;grid-template-columns:1fr 1fr;justify-content:space-between;align-items:baseline}}
 td:has(> span:empty){{display:none}}
 td:before{{content:attr(data-label);text-align:left;color:#aeb3be}}

}}
</style>
<header>CASH FLOW STUDY &nbsp; / &nbsp; 26 DEC 2026 &nbsp; / &nbsp; Shaoyang Chen</header>
<article><div><h1>Who covered capital spending?</h1>
<p>Microsoft, Alphabet, Amazon and Meta spent <strong>{rolling[-1][1]}</strong> of operating cash flow on capital assets in the four quarters through September 2026. They had USD {r[3]} billion left before other uses. Amazon alone among the four spent more than it generated.</p>
</div><section><h2>Capex as a share of operating cash flow</h2>
<p>Each bar ends in the quarter shown. At 100%, cash capex uses all operating cash flow (OCF).</p>
{chart}</section></article>
<h2>Five companies, two closing dates</h2>
<p>USD billions throughout. Oracle ends in November and stands alone. Dates show the first and last quarter ends. Differences use unrounded amounts.</p>
{table('summary')}
<p>Adding new finance and operating leases raises the ratio from {rolling[-1][3]} to {highlight(rolling[-1][4])} for Microsoft, Alphabet and Amazon together. Lease additions are noncash. Meta lacks quarterly inputs. Signed leases awaiting commencement span future years and enter neither ratio.</p>
<h2>Borrowing and liquidity</h2>{table('funding')}
<p>Alphabet raised debt and equity while its liquid assets grew. Cash is pooled. These figures cannot identify what a loan funded. Oracle's separate financing line remains unclassified. Equity covers identified public issuance only.</p>
<h2>Finance leases</h2>{table('finance_leases')}
<h2>Rolling four-quarter comparisons</h2>
<p>Matched columns use only the companies listed on each row. The last two columns keep the same pair throughout.</p>{table('rolling')}
<h2>What if we remove advances?</h2>
<p>Oracle reports deposits. The others use changes in deferred revenue where available. These adjustments have different meanings.</p>{table('advances')}
<footer>Company-wide capex extends beyond AI. Unpaid equipment can shift spending between periods. Of 61 lease observations, 40 were checked against primary material in the original study, 18 remain secondary and 3 are unavailable. Only primary observations enter the summary. <a href="../data/uncommenced.csv">Lease evidence</a> · <a href="../data/cells.csv">Quarterly evidence</a> · <a href="../METHOD.md">Method</a> · <a href="../CHECKS.md">Checks</a></footer></html>"""
(out / "index.html").write_text(page, encoding="utf-8")
