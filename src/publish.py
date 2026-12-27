"""Generate tables and report from results.json."""

import csv, html, json, sys
from pathlib import Path

H = Path(__file__).resolve().parent
D = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
N = {
    "MSFT": "Microsoft",
    "GOOGL": "Alphabet",
    "AMZN": "Amazon",
    "META": "Meta",
    "ORCL": "Oracle",
}
FOUR = ["MSFT", "GOOGL", "AMZN", "META"]
Q12 = [
    f"{y}Q{q}"
    for y in range(2023, 2027)
    for q in (1, 2, 3, 4)
    if "2023Q4" <= f"{y}Q{q}" <= "2026Q3"
]
CAP = "Capex-related short-term financing"
W = {t: D[t]["four"]["Latest"] for t in N}
signed = {
    (x["Company"], x["Quarter"]): x
    for x in csv.DictReader(open(out / "uncommenced.csv", encoding="utf-8-sig"))
}


def b(t, k, w=None):
    x = (w or W[t]).get(k)
    return None if x is None or x["v"] is None else x["v"] / 1e9


def stock(t):
    if t not in ("GOOGL", "ORCL"):
        return 0.0
    v = [b(t, k) for k in ("Common stock proceeds", "Preferred stock proceeds")]
    return None if None in v else sum(v)


f1 = lambda v, no="Missing": no if v is None else f"{v:,.1f}".replace("-", "−")
pc = lambda v, no="Missing": no if v is None else f"{v:.0%}"
last = lambda t: signed[t, "2026Q4" if t == "ORCL" else "2026Q3"]
e = html.escape


def table(head, rows):
    return (
        '<div class="scroll"><table><thead><tr>'
        + "".join(f"<th>{e(h)}</th>" for h in head)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for r in rows
        )
        + "</tbody></table></div>"
    )


def save(name, head, rows):
    with open(out / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([head, *rows])


four = D["Group"]["Latest"]
old = D["Group"]["Two years earlier"]
total = lambda k: sum(b(t, k) for t in FOUR)
span = lambda t: f"{W[t]['Quarter ends'][0]} to {W[t]['Quarter ends'][1]}"

main_head = [
    "Company",
    "OCF",
    "Capex",
    "OCF less capex",
    "Capex / OCF",
    "With lease additions / OCF",
    "Uncommenced leases at end",
]
main_rows = [
    [
        N[t],
        f1(b(t, "OCF")),
        f1(b(t, "Capex")),
        f1(b(t, "OCF") - b(t, "Capex")),
        pc(W[t]["Ratios"]["only"]),
        pc(W[t]["Ratios"]["also"], "Missing - no quarterly additions"),
        f1(float(last(t)["USD bn"])),
    ]
    for t in N
]
main_rows.insert(
    4,
    [
        "Four companies",
        f1(total("OCF")),
        f1(total("Capex")),
        f1(total("OCF") - total("Capex")),
        pc(four["only"]),
        f"First three only: {pc(four['only_full'])} to {pc(four['also_full'])}",
        f1(sum(float(last(t)["USD bn"]) for t in FOUR)),
    ],
)
src_head = [
    "Company",
    "OCF less capex",
    "Net borrowing (debt only)",
    "Equity proceeds",
    "Finance lease additions",
    "Operating lease additions",
    "Change in cash and short-term investments",
    CAP,
]
src_rows = [
    [
        N[t],
        f1(b(t, "OCF") - b(t, "Capex")),
        f1(b(t, "Net borrowing")),
        (
            "None"
            if t not in ("GOOGL", "ORCL")
            else ("At least " if t == "ORCL" else "") + f1(stock(t))
        ),
        f1(b(t, "Finance lease additions")),
        f1(b(t, "Operating lease additions")),
        f1(b(t, "Change in cash and short-term investments")),
        f1(b(t, CAP)) + " (Nature unverified)" if t == "ORCL" else "",
    ]
    for t in N
]
lea_head = ["Company", "Additions", "Principal paid", "Closing liability"]
lea_rows = [
    [
        N[t],
        *[
            f1(b(t, k))
            for k in (
                "Finance lease additions",
                "Finance lease principal",
                "Ending finance lease liability",
            )
        ],
    ]
    for t in N
]
win_head = [
    "Window",
    "Four companies capex / OCF",
    "Complete lease data",
    "Matched capex / OCF",
    "Matched including leases",
    "Microsoft + Amazon capex / OCF",
    "Microsoft + Amazon including leases",
]
p1 = lambda v: "" if v is None else f"{v:.1%}"
win_rows = [
    [
        w,
        p1(a["only"]),
        ", ".join(N[t] for t in a["full"]),
        p1(a.get("only_full")),
        p1(a.get("also_full")),
        p1(c.get("only_full")),
        p1(c.get("also_full")),
    ]
    for w, a, c in D["Windows"]
]


def pre(t):
    k = "Customer advances" if t == "ORCL" else "Change in deferred revenue"
    v = b(t, k)
    o = b(t, "OCF")
    return [
        N[t],
        {"ORCL": "Customer advances", "META": "No cash flow line"}.get(
            t, "Change in deferred revenue"
        ),
        f1(o),
        f1(v),
        f1(None if v is None else o - v),
        pc(None if v is None else b(t, "Capex") / (o - v)),
    ]


pre_head = [
    "Company",
    "Line removed",
    "OCF",
    "Amount",
    "Adjusted OCF",
    "Capex / adjusted OCF",
]
pre_rows = [pre(t) for t in N]
QC = [
    "OCF",
    "Capex",
    "Debt proceeds",
    "Debt repayments",
    "Net short-term debt flows",
    "Short-term proceeds",
    "Short-term repayments",
    "Net borrowing",
    CAP,
    "Common stock proceeds",
    "Preferred stock proceeds",
    "Finance lease additions",
    "Finance lease principal",
    "Finance lease liability",
    "Operating lease additions",
    "Operating lease liability",
    "Cash and short-term investments",
    "Change in cash and short-term investments",
    "Dividends",
    "Buybacks",
    "Change in deferred revenue",
    "Customer advances",
]


def quarters(t):
    ks = [k for k in QC if any(k in q for q in D[t]["quarters"].values())]
    return ["Quarter", "Quarter end", *ks, "Uncommenced leases", "Lease evidence"], [
        [
            q,
            r["end"],
            *[f1(None if r.get(k) is None else r[k] / 1e9, "") for k in ks],
            signed[t, q]["USD bn"],
            signed[t, q]["Evidence status"],
        ]
        for q, r in D[t]["quarters"].items()
    ]


if __name__ == "__main__":
    out.mkdir(parents=True, exist_ok=True)
    save(
        "summary.csv",
        [*main_head, "Quarter ends", "Lease evidence"],
        [
            [
                *r,
                (
                    "2025-12-31 to 2026-09-30"
                    if r[0] == "Four companies"
                    else span(next(t for t in N if N[t] == r[0]))
                ),
                (
                    "Primary checked"
                    if all(last(t)["Evidence status"] == "Primary checked" for t in N)
                    else "Includes secondary"
                ),
            ]
            for r in main_rows
        ],
    )
    save("funding.csv", src_head, src_rows)
    save("finance_leases.csv", lea_head, lea_rows)
    save("rolling.csv", win_head, win_rows)
    save("advances.csv", pre_head, pre_rows)
    with open(out / "quarterly.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for t in N:
            h, r = quarters(t)
            w.writerows([[N[t] + ", USD bn"], h, *r, []])
