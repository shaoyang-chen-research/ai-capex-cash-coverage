"""Calculate quarterly and four-quarter values."""

import csv, json, sys
from pathlib import Path
import base

CAP = "Capex-related short-term financing"
PRE = "IncreaseDecreaseInContractWithCustomerLiability"
CASH = {
    "MSFT": ["CashAndCashEquivalentsAtCarryingValue", "ShortTermInvestments"],
    "ORCL": [
        "CashAndCashEquivalentsAtCarryingValue",
        "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
    ],
}
FOUR = ["MSFT", "GOOGL", "AMZN", "META"]


class Company(base.Company):
    def __init__(self, t, facts, read=()):
        self.asof = None
        super().__init__(t, facts, read)
        self.items["Change in deferred revenue"] = [(PRE, 1)]
        if t == "GOOGL":
            self.items["Combined debt and finance lease repayments"] = self.items.pop(
                "Debt repayments"
            )
            self.items["Debt repayments"] = []
        if t == "ORCL":
            self.items[CAP] = []

    def rows(self, tag):
        return [
            y for y in super().rows(tag) if self.asof is None or y["filed"] <= self.asof
        ]

    def at(self, day, item, start, end):
        """The number as the filings gave it up to that day."""
        old = self.asof, self.memo
        self.asof, self.memo = day, {}
        try:
            return self.total(item, start, end)
        finally:
            self.asof, self.memo = old

    def zero(self, item, start, end):
        if (
            item == "Finance lease additions"
        ):  # cannot be negative either: a year that says zero has zero in each part
            for y in self.rows(base.OCF):
                if (
                    y["start"] == start
                    and y["end"] > end
                    and base.quarters(y)
                    and (c := self.cell(item, start, y["end"]))
                    and c["v"] == 0
                ):
                    return f"to {y['end']} YTD reports 0", c
        return super().zero(item, start, end)

    def left(self, start, end, accn=None):
        """The whole financing section has to add up with the lines as the company files them, using the original statement categories."""
        mine, self.items = self.items, {**base.SAME, **base.FLOW[self.t]}
        try:
            return super().left(start, end, accn)
        finally:
            self.items = mine

    def total(self, item, start, end):
        if self.t == "GOOGL" and item == "Debt repayments":
            a, b = super().total(
                "Combined debt and finance lease repayments", start, end
            ), super().total("Finance lease principal", start, end)
            return (
                (
                    a[0] - b[0],
                    a[1] + b[1],
                    "Reported repayments less reported finance lease principal",
                )
                if a and b
                else None
            )
        if self.t == "ORCL" and item in (CAP, "Net short-term debt flows"):
            more = self.extra("Net short-term debt flows", start, end)
            if any(not x["tag"].startswith(CAP) for x in more):
                return None  # one line holds commercial paper and the other together
            if item == CAP:
                if more:
                    return (
                        sum(x["v"] for x in more),
                        more,
                        "Supplemental company document",
                    )
                r = self.left(start, end)
                if r and r["v"] == 0:
                    return (
                        0,
                        [
                            {
                                "v": 0,
                                "tag": base.FIN,
                                "accn": r["accn"],
                                "form": "",
                                "filed": "",
                                "start": start,
                                "end": end,
                            }
                        ],
                        "Absent and financing section reconciles",
                    )
                return None
            c = self.cell(item, start, end)
            z = None if c else self.zero(item, start, end)
            return (c["v"], [c], "") if c else (0, [z[1]], z[0]) if z else None
        return super().total(item, start, end)

    def quarter(self, item, end):
        r = super().quarter(item, end)
        # A total and the part taken off it have to come from the same time. If a later filing moved something out of the part but the total was never filed again, the newest part is the wrong one.
        s = max(x for x in self.years if x < end)
        prev = [e for e in self.ends("0") if s < e < end]
        now = (
            self.total(item, s, end)
            if prev
            and r["how"].startswith("YTD subtraction")
            and (self.t, item) not in base.ONLY
            else None
        )
        if now and (day := max((x["filed"] for x in now[1]), default="")):
            then = self.at(day, item, s, prev[-1])
            if then and now[0] - then[0] != r["v"]:
                r = {
                    "v": now[0] - then[0],
                    "how": f"YTD subtraction, prior YTD as of {day} (only prior YTD revised later). Mixing vintages overstates by {(r['v'] - now[0] + then[0]) / 1e6:,.0f} USD million",
                    "src": now[1] + then[1],
                }
        if r["v"] is None and self.t == "GOOGL" and item == "Debt repayments":
            r["how"] = "Unverified: No separate quarterly finance lease principal"
        if (
            r["v"] is None
            and self.t == "ORCL"
            and item in (CAP, "Net short-term debt flows")
        ):
            r["how"] = (
                "Unverified: Commercial paper combined with other financing through 2026-02-28"
                if end[:7] in ("2026-02", "2026-05")
                else "Unverified: No separate amount found"
            )
        return r

    def four(self, item, ends):
        """Total of the four quarters that end on `ends`."""
        q = [self.quarter(item, e) for e in ends]
        if all(x["v"] is not None for x in q):
            return {
                "v": sum(x["v"] for x in q),
                "how": "Sum of four quarters",
                "src": [y for x in q for y in x["src"]],
            }
        every = self.ends("0")
        before = every[every.index(ends[0]) - 1]
        end = ends[-1]
        s1 = max(x for x in self.years if x < end)
        s0 = max(x for x in self.years if x < before)
        now = self.total(item, s1, end)
        year = [e for e in every if s0 < e < s1]
        if now and len([e for e in every if s1 < e <= end]) == 4:
            return {"v": now[0], "how": "Reported full year", "src": now[1]}
        if s0 != s1 and year:
            full, part = self.total(item, s0, year[-1]), (
                self.total(item, s0, before) if before != year[-1] else (0, [], "")
            )
            if before == year[-1]:
                full = (0, [], "")
            if now and full and part:
                return {
                    "v": full[0] - part[0] + now[0],
                    "how": "Full year less prior YTD plus current YTD",
                    "src": full[1] + part[1] + now[1],
                }
        if (
            self.t == "ORCL"
            and item == "Common stock proceeds"
            and s0 != s1
            and before != year[-1]
        ):
            # Until May 2026 one line held stock sold to the public AND to staff. The known quarters are a floor; that line for the missing months is the most that can be missing.
            both = lambda e: max(
                (
                    y
                    for y in self.rows(base.COMMON)
                    if y["start"] == s0
                    and y["end"] == e
                    and y["filed"] < base.ONLY["ORCL", item][0]
                ),
                key=lambda y: y["filed"],
            )["val"]
            return {
                "v": sum(x["v"] or 0 for x in q),
                "how": f"Lower bound. From {before} through {year[-1]}, combined public and employee proceeds of {(both(year[-1]) - both(before)) / 1e6:,.0f} USD million, excluded because inseparable",
                "src": [y for x in q for y in x["src"]],
            }
        return {
            "v": None,
            "how": "Missing: "
            + " / ".join(
                dict.fromkeys(
                    f"{e} {x['how']}" for e, x in zip(ends, q) if x["v"] is None
                )
            ),
            "src": [],
        }

    def cash(self, end):
        tags = CASH.get(
            self.t,
            ["CashAndCashEquivalentsAtCarryingValue", "MarketableSecuritiesCurrent"],
        )
        got = [
            max(
                (y for y in self.rows(t) if y["end"] == end and "start" not in y),
                key=lambda y: (y["filed"], y["accn"]),
                default=None,
            )
            for t in tags
        ]
        if not all(got):
            return {"v": None, "how": f"None {end} balance", "src": []}
        return {
            "v": sum(y["val"] for y in got),
            "how": "Cash and equivalents plus short-term securities",
            "src": [
                {
                    "v": y["val"],
                    "tag": t,
                    "accn": y["accn"],
                    "form": y["form"],
                    "filed": y["filed"],
                    "end": end,
                }
                for t, y in zip(tags, got)
            ],
        }


NET = [
    ("Debt proceeds", 1),
    ("Debt repayments", -1),
    ("Net short-term debt flows", 1),
    ("Short-term proceeds", 1),
    ("Short-term repayments", -1),
]


def ratios(d):
    """The two numbers side by side. `also` stays None when a lease number is missing: missing is not zero."""
    o, c, f, l = (
        d[k]["v"]
        for k in (
            "OCF",
            "Capex",
            "Finance lease additions",
            "Operating lease additions",
        )
    )
    return {
        "only": c / o,
        "also": None if None in (f, l) else (c + f + l) / o,
        "least": None if l is None else (c + l) / o,
    }


def together(four, names):
    """Several companies as one. Both numbers come from the same companies."""
    full = [t for t in names if ratios(four[t])["also"] is not None]
    s = lambda ts, k: sum(four[t][k]["v"] for t in ts)
    out = {
        "names": names,
        "ocf": s(names, "OCF"),
        "capex": s(names, "Capex"),
        "full": full,
    }
    out["only"] = out["capex"] / out["ocf"]
    if full:
        out["only_full"] = s(full, "Capex") / s(full, "OCF")
        out["also_full"] = sum(
            s(full, k)
            for k in ("Capex", "Finance lease additions", "Operating lease additions")
        ) / s(full, "OCF")
    return out


def main(raw, read, out):
    read = list(csv.DictReader(open(read, encoding="utf-8-sig")))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    data = {}
    cells = []
    tot = []
    made = {}
    traces = [["Company", "Window or date", "Item", "USD", "Method", "Source"]]
    show = lambda src: " | ".join(
        f"{x['tag']} {x.get('start', '')}..{x['end']} = {x['v']} [{x['accn']} {x['form']} {x['filed']}]"
        for x in src
    )
    for t in base.NAMES:
        c = Company(t, json.loads((Path(raw) / f"{t}.facts.json").read_text()), read)
        ends = c.ends()
        every = c.ends("0")
        made[t] = c
        d = data[t] = {"quarters": {}, "four": {}}
        first = every[every.index(ends[0]) - 1]
        opening = c.cash(first)
        traces.append(
            [
                t,
                first,
                "Opening cash and short-term investments",
                opening["v"],
                opening["how"],
                show(opening["src"]),
            ]
        )
        for e in ends:
            q = d["quarters"][base.label(e)] = {"end": e}
            before = every[every.index(e) - 1]
            for item in [*c.items, *base.STOCK, "Cash and short-term investments"]:
                r = (
                    c.cash(e)
                    if item == "Cash and short-term investments"
                    else (
                        c.balance(item, e) if item in base.STOCK else c.quarter(item, e)
                    )
                )
                q[item] = r["v"]
                cells.append(
                    [
                        t,
                        base.label(e),
                        e,
                        item,
                        "" if r["v"] is None else r["v"],
                        r["how"],
                        show(r["src"]),
                    ]
                )
            v = [q.get(k) for k, _ in NET if k in q]
            q["Net borrowing"] = (
                None if None in v else sum(q[k] * s for k, s in NET if k in q)
            )
            a, b = c.cash(e)["v"], c.cash(before)["v"]
            q["Change in cash and short-term investments"] = (
                None if None in (a, b) else a - b
            )
        # windows: the four companies on calendar quarters, Oracle on its own latest four quarters; the older one shows how it changed
        w = {
            "Latest": [e for e in ends if t == "ORCL" or base.label(e) <= "2026Q3"][
                -4:
            ],
            "Two years earlier": (
                [e for e in ends if "2023Q4" <= base.label(e) <= "2024Q3"]
                if t != "ORCL"
                else ends[-12:-8]
            ),
        }
        if t == "META":
            w["FY 2025"] = [
                e for e in ends if e[:4] == "2025"
            ]  # its quarterly reports of 2025 and 2026 have no new leases, the annual report has
        if t == "ORCL":
            w["Through 2026-08-31"] = ends[-5:-1]
        for name, es in w.items():
            f = {i: c.four(i, es) for i in c.items}
            before = every[every.index(es[0]) - 1]
            f["Quarter ends"] = [es[0], es[-1]]
            parts = [(f[k], s) for k, s in NET if k in f]
            none = [x["how"] for x, _ in parts if x["v"] is None]
            f["Net borrowing"] = (
                {"v": None, "how": none[0]}
                if none
                else {
                    "v": sum(x["v"] * s for x, s in parts),
                    "how": "Proceeds less repayments including short-term flows (debt only)",
                }
            )
            a, b = c.cash(es[-1]), c.cash(before)
            f["Change in cash and short-term investments"] = {
                "v": a["v"] - b["v"],
                "how": f"{es[-1]} less {before}",
                "src": a["src"] + b["src"],
            }
            f["Ending cash and short-term investments"] = a
            for i in base.STOCK:
                f["Ending " + i[0].lower() + i[1:]] = c.balance(i, es[-1])
            f["Ratios"] = ratios(f)
            d["four"][name] = f
            tot += [
                [
                    t,
                    name,
                    *f["Quarter ends"],
                    k,
                    "" if x["v"] is None else x["v"],
                    x["how"],
                    show(x.get("src", [])),
                ]
                for k, x in f.items()
                if k not in ("Quarter ends", "Ratios")
            ]
    # the financing section of every company and period, with one ruler: total minus every line, from one filing
    chk = [
        [t, e, r["v"], " / ".join(r["missing"]), r["accn"]]
        for t in base.NAMES
        for e in made[t].ends()
        if (r := made[t].left(max(x for x in made[t].years if x < e), e))
    ]
    # nine windows of four quarters, the four companies as one. The second number needs every lease line, so it names who is in it.
    Q = base.every(base.FIRST, base.LAST)
    nine = []
    for i in range(9):
        four = {}
        for t in FOUR:
            c = made[t]
            es = [data[t]["quarters"][q]["end"] for q in Q[i : i + 4]]
            four[t] = {
                k: c.four(k, es)
                for k in (
                    "OCF",
                    "Capex",
                    "Finance lease additions",
                    "Operating lease additions",
                )
            }
            for item, x in four[t].items():
                traces.append(
                    [t, f"{Q[i]} to {Q[i+3]}", item, x["v"], x["how"], show(x["src"])]
                )
        nine.append(
            [
                f"{Q[i]} to {Q[i + 3]}",
                together(four, FOUR),
                together(four, ["MSFT", "AMZN"]),
            ]
        )
    with (out / "window_inputs.csv").open("w", newline="") as stream:
        csv.writer(stream).writerows(traces)
    data["Windows"] = nine
    for x in [data[t] for t in base.NAMES]:
        for f in x["four"].values():
            for y in f.values():
                if isinstance(y, dict):
                    y.pop("src", None)
    data["Group"] = {
        w: together({t: data[t]["four"][w] for t in FOUR}, FOUR)
        for w in ("Latest", "Two years earlier")
    }
    for name, head, rows in (
        (
            "cells.csv",
            [
                "Company",
                "Quarter",
                "End",
                "Item",
                "USD",
                "Method",
                "Evidence (tag period = signed USD [accession form filed])",
            ],
            cells,
        ),
        (
            "totals.csv",
            [
                "Company",
                "Window",
                "First quarter end",
                "Last quarter end",
                "Item",
                "USD",
                "Method",
                "Source",
            ],
            tot,
        ),
        (
            "financing_check.csv",
            ["Company", "YTD through", "Residual USD", "Omitted lines", "Accession"],
            chk,
        ),
    ):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows([head, *rows])
    (out / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(len(cells), "cells,", len(chk), "financing periods")


if __name__ == "__main__":
    main(*sys.argv[1:4])
