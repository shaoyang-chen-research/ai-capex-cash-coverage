"""Filing selection and quarter arithmetic."""

import csv, json, sys
from datetime import date
from pathlib import Path

F = date.fromisoformat
NAMES = {
    "MSFT": "Microsoft",
    "GOOGL": "Alphabet",
    "AMZN": "Amazon",
    "META": "Meta",
    "ORCL": "Oracle",
}
FIRST, LAST = "2023Q4", "2026Q3"
OCF, FIN = (
    "NetCashProvidedByUsedInOperatingActivities",
    "NetCashProvidedByUsedInFinancingActivities",
)
PPE = "PaymentsToAcquirePropertyPlantAndEquipment"
FL, OL = (
    "RightOfUseAssetObtainedInExchangeForFinanceLeaseLiability",
    "RightOfUseAssetObtainedInExchangeForOperatingLeaseLiability",
)
SHORT = "ProceedsFromRepaymentsOfShortTermDebtMaturingInThreeMonthsOrLess"
COMMON, PREF = (
    "ProceedsFromIssuanceOfCommonStock",
    "ProceedsFromIssuanceOfConvertiblePreferredStock",
)
# item: [(tag, sign), ...]. The first tag a filing uses for the period counts; the others are other names of the SAME line.
SAME = {
    "OCF": [(OCF, 1)],
    "Finance lease additions": [(FL, 1)],
    "Operating lease additions": [(OL, 1)],
    "Finance lease principal": [("FinanceLeasePrincipalPayments", 1)],
    "Net financing cash flow": [(FIN, 1)],
}
FLOW = {
    "MSFT": {
        "Capex": [(PPE, 1)],
        "Debt proceeds": [("ProceedsFromDebtMaturingInMoreThanThreeMonths", 1)],
        "Debt repayments": [("RepaymentsOfDebtMaturingInMoreThanThreeMonths", 1)],
        "Net short-term debt flows": [
            (SHORT, 1),
            ("ProceedsFromShortTermDebtMaturingInThreeMonthsOrLess", 1),
            ("RepaymentsOfShortTermDebtMaturingInThreeMonthsOrLess", -1),
        ],
        "Dividends": [("PaymentsOfDividendsCommonStock", 1)],
        "Buybacks": [("PaymentsForRepurchaseOfCommonStock", 1)],
    },
    "GOOGL": {
        "Capex": [(PPE, 1)],
        "Debt proceeds": [("ProceedsFromDebtNetOfIssuanceCosts", 1)],
        "Debt repayments": [("RepaymentsOfDebtAndCapitalLeaseObligations", 1)],
        "Common stock proceeds": [(COMMON, 1)],
        "Preferred stock proceeds": [(PREF, 1)],
        "Dividends": [("PaymentsOfDividends", 1), ("PaymentsOfOrdinaryDividends", 1)],
        "Buybacks": [("PaymentsForRepurchaseOfCommonStock", 1)],
    },
    "AMZN": {
        "Capex": [("PaymentsToAcquireProductiveAssets", 1), (PPE, 1)],
        "Debt proceeds": [("ProceedsFromIssuanceOfLongTermDebt", 1)],
        "Debt repayments": [("RepaymentsOfLongTermDebt", 1)],
        "Short-term proceeds": [("ProceedsFromShortTermDebt", 1)],
        "Short-term repayments": [("RepaymentsOfShortTermDebt", 1)],
        "Buybacks": [("PaymentsForRepurchaseOfCommonStock", 1)],
    },
    "META": {
        "Capex": [(PPE, 1)],
        "Debt proceeds": [("ProceedsFromIssuanceOfLongTermDebt", 1)],
        "Dividends": [("PaymentsOfDividends", 1)],
        "Buybacks": [("PaymentsForRepurchaseOfCommonStock", 1)],
    },
    "ORCL": {
        "Capex": [(PPE, 1)],
        "Debt proceeds": [
            ("ProceedsFromIssuanceOfSeniorLongTermDebt", 1),
            ("ProceedsFromIssuanceOfLongTermDebt", 1),
        ],
        "Debt repayments": [("RepaymentsOfDebt", 1)],
        "Net short-term debt flows": [
            ("ProceedsFromRepaymentsOfCommercialPaper", 1),
            ("ProceedsFromIssuanceOfCommercialPaper", 1),
            ("RepaymentsOfCommercialPaper", -1),
        ],
        "Common stock proceeds": [(COMMON, 1)],
        "Preferred stock proceeds": [(PREF, 1)],
        "Dividends": [("PaymentsOfDividendsCommonStock", 1)],
        "Buybacks": [("PaymentsForRepurchaseOfCommonStock", 1)],
        "Customer advances": [("ProceedsFromDepositsFromCustomers", 1)],
    },
}
STOCK = {
    "Finance lease liability": [
        ["FinanceLeaseLiability"],
        ["FinanceLeaseLiabilityCurrent", "FinanceLeaseLiabilityNoncurrent"],
    ],
    "Operating lease liability": [
        ["OperatingLeaseLiability"],
        ["OperatingLeaseLiabilityCurrent", "OperatingLeaseLiabilityNoncurrent"],
    ],
}
# Oracle's filings of September 2026 and later show stock sold to the public on its own line. Before that the same tag also held what staff paid for shares: another line.
ONLY = {
    ("ORCL", "Common stock proceeds"): (
        "2026-09-01",
        "Public and employee share sales combined",
    )
}
POSITIVE = {
    "Debt proceeds",
    "Debt repayments",
    "Short-term proceeds",
    "Short-term repayments",
    "Buybacks",
    "Dividends",
    "Common stock proceeds",
    "Preferred stock proceeds",
    "Customer advances",
}  # cannot be negative: zero for the longer period = zero for each part
# Every line of the financing section, sign as in the total. A line that a filing leaves out counts as zero here; what is left over must be explained.
LINES = {
    "MSFT": {
        "Debt proceeds": 1,
        "Debt repayments": -1,
        "Net short-term debt flows": 1,
        "Dividends": -1,
        "Buybacks": -1,
        COMMON: 1,
        "ProceedsFromPaymentsForOtherFinancingActivities": 1,
    },
    "GOOGL": {
        "Debt proceeds": 1,
        "Debt repayments": -1,
        "Common stock proceeds": 1,
        "Preferred stock proceeds": 1,
        "Dividends": -1,
        "Buybacks": -1,
        "ProceedsFromMinorityShareholders": 1,
        "ProceedsFromPaymentsForOtherFinancingActivities": 1,
    },
    "AMZN": {
        "Debt proceeds": 1,
        "Debt repayments": -1,
        "Short-term proceeds": 1,
        "Short-term repayments": -1,
        "Finance lease principal": -1,
        "Buybacks": -1,
    },
    "META": {
        "Debt proceeds": 1,
        "Finance lease principal": -1,
        "Dividends": -1,
        "Buybacks": -1,
        "PaymentsRelatedToTaxWithholdingForShareBasedCompensation": -1,
        "ProceedsFromPaymentsForOtherFinancingActivities": 1,
    },
    "ORCL": {
        "Debt proceeds": 1,
        "Debt repayments": -1,
        "Net short-term debt flows": 1,
        "Common stock proceeds": 1,
        "Preferred stock proceeds": 1,
        "Dividends": -1,
        "Buybacks": -1,
        "PaymentsRelatedToTaxWithholdingForShareBasedCompensation": -1,
        "ProceedsFromPaymentsForOtherFinancingActivities": 1,
    },
}


def ok(y):
    return y["form"].split("/")[0] in ("10-Q", "10-K")


def days(y):
    return (F(y["end"]) - F(y["start"])).days + 1


def quarters(y):
    """1 to 4 for a period of whole quarters, else None (a few odd lengths exist: ten quarters, five weeks)."""
    n = days(y)
    return next((q for q in (1, 2, 3, 4) if abs(n - 91.3 * q) <= 6), None)


def label(end):
    """Calendar quarter that shares the most months with the three months ending at `end`."""
    e = F(end)
    m = e.month - 1
    y = e.year  # the middle month decides
    if m == 0:
        y, m = y - 1, 12
    return f"{y}Q{(m - 1) // 3 + 1}"


def every(first, last):
    y, q = int(first[:4]), int(first[5])
    out = []
    while f"{y}Q{q}" <= last:
        out.append(f"{y}Q{q}")
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)
    return out


class Company:
    def __init__(self, t, facts, read=()):
        self.t = t
        self.read = [x for x in read if x["Company"] == t]
        self.g = facts["facts"]["us-gaap"]
        self.items = {**SAME, **FLOW[t]}
        self.used = {}
        self.dropped = {}
        self.years = self.fiscal()
        self.memo = {}

    def rows(self, tag):
        out = []
        for y in self.g.get(tag, {}).get("units", {}).get("USD", []):
            if ok(y):
                out.append(y)
            else:
                self.dropped[tag, y["accn"], y.get("start"), y["end"]] = y["form"]
        return out

    def fiscal(self):
        """Fiscal year starts: the starts of the full years, and of the year still running."""
        full = [
            y
            for y in self.rows(OCF)
            if quarters(y) == 4 and y["form"].startswith("10-K") and y["fp"] == "FY"
        ]
        new = {}
        for y in full:
            new.setdefault(y["accn"], []).append(y)
        starts = {y["start"] for v in new.values() for y in v}
        last = max(y["end"] for y in full)
        starts |= {
            y["start"]
            for y in self.rows(OCF)
            if y["start"] > last and (F(y["start"]) - F(last)).days <= 1
        }
        return sorted(starts)

    def cell(self, item, start, end):
        """The number the NEWEST 10-Q or 10-K gives for this exact period, whatever name it uses for the line there. None if no filing has it."""
        k = (item, start, end)
        if k in self.memo:
            return self.memo[k]
        tags = self.items.get(item) or [(item, 1)]
        found = []
        for rank, (tag, sign) in enumerate(tags):
            found += [
                (y["filed"], y["accn"], -rank, y, tag, sign)
                for y in self.rows(tag)
                if y.get("start") == start
                and y["end"] == end
                and y["filed"] >= ONLY.get((self.t, item), ("",))[0]
            ]
        r = None
        if found:
            _, accn, _, y, tag, sign = max(found, key=lambda x: x[:3])
            r = {
                "v": sign * y["val"],
                "tag": tag,
                "accn": accn,
                "form": y["form"],
                "filed": y["filed"],
                "start": start,
                "end": end,
            }
        self.memo[k] = r
        return r

    def extra(self, item, start, end):
        """Lines of this item that are not in the SEC's structured data, read in the company's own papers."""
        return [
            {
                "v": int(x["USD million"]) * 1000000,
                "tag": x["Line"],
                "accn": x["Document"],
                "form": "",
                "filed": "",
                "start": start,
                "end": end,
            }
            for x in self.read
            if x["Input key"] == item and x["Start"] == start and x["End"] == end
        ]

    def left(self, start, end, accn=None):
        """Financing total minus every financing line, all from ONE filing (the newest with the total). None if there is no total."""
        tot = [
            y
            for y in self.rows(FIN)
            if y.get("start") == start
            and y["end"] == end
            and (accn is None or y["accn"] == accn)
        ]
        if not tot:
            return None
        y0 = max(tot, key=lambda y: (y["filed"], y["accn"]))
        s = y0["val"]
        missing = []
        for item, sg in LINES[self.t].items():
            hit = None
            for tag, sign in self.items.get(item) or [(item, 1)]:
                x = [
                    y
                    for y in self.rows(tag)
                    if y.get("start") == start
                    and y["end"] == end
                    and y["accn"] == y0["accn"]
                ]
                if x:
                    hit = sign * x[0]["val"]
                    break
            if hit is None:
                missing.append(item)
            else:
                s -= sg * hit
        for x in self.read:
            if x["Start"] == start and x["End"] == end:
                s -= int(x["USD million"]) * 1000000
        return {"v": s, "missing": missing, "accn": y0["accn"]}

    def zero(self, item, start, end):
        """A line the statement leaves out is zero only if the filings prove it."""
        if item in POSITIVE:
            for y in self.rows(OCF):  # a longer period of the same year that says zero
                if (
                    y["start"] == start
                    and y["end"] > end
                    and quarters(y)
                    and (c := self.cell(item, start, y["end"]))
                    and c["v"] == 0
                ):
                    return f"to {y['end']} YTD reports 0", c
        if item in LINES[self.t]:
            r = self.left(start, end)
            if r and item in r["missing"] and r["v"] == 0:
                return "Omitted and remaining lines reconcile to financing total", {
                    "v": 0,
                    "tag": FIN,
                    "accn": r["accn"],
                    "form": "",
                    "filed": "",
                    "start": start,
                    "end": end,
                }
        return None

    def total(self, item, start, end):
        c = self.cell(item, start, end)
        more = self.extra(item, start, end)
        add = sum(x["v"] for x in more)
        if c:
            return (
                c["v"] + add,
                [c, *more],
                "Includes supplemental line" if more else "",
            )
        if more:
            return add, more, "Supplemental company document"
        z = self.zero(item, start, end)
        return (0, [z[1]], z[0]) if z else None

    def quarter(self, item, end):
        """One quarter: this cumulative number minus the one before it in the same fiscal year. If the filings have no cumulative pair, the quarter as printed."""
        ends = sorted({y["end"] for y in self.rows(OCF) if quarters(y)})
        s = max(x for x in self.years if x < end)
        prev = [e for e in ends if s < e < end]
        now = self.total(item, s, end)
        why = ""
        if now and not prev:
            return {
                "v": now[0],
                "how": "Fiscal Q1 as reported or inferred"
                + (" / " + now[2] if now[2] else ""),
                "src": now[1],
            }
        if now and prev:
            before = self.total(item, s, prev[-1])
            if before:
                return {
                    "v": now[0] - before[0],
                    "how": "YTD subtraction"
                    + "".join(" / " + x for x in (now[2], before[2]) if x),
                    "src": now[1] + before[1],
                }
            why = f"YTD available through {end} but missing through {prev[-1]} value"
        begin = date.fromordinal(F(prev[-1]).toordinal() + 1).isoformat() if prev else s
        c = self.cell(item, begin, end)
        if c:
            return {
                "v": c["v"],
                "how": "Reported quarter used because YTD pair unavailable",
                "src": [c],
            }
        return {
            "v": None,
            "how": (
                ONLY[self.t, item][1]
                if (self.t, item) in ONLY
                else why or f"10-Q or 10-K missing value through {end} "
            ),
            "src": [],
        }

    def balance(self, item, end):
        for tags in STOCK[item]:
            got = [
                max(
                    (y for y in self.rows(t) if y["end"] == end and "start" not in y),
                    key=lambda y: (y["filed"], y["accn"]),
                    default=None,
                )
                for t in tags
            ]
            if all(got):
                return {
                    "v": sum(y["val"] for y in got),
                    "how": (
                        "Closing balance" if len(tags) == 1 else "Current + noncurrent"
                    ),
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
        return {"v": None, "how": f"10-Q or 10-K missing {end} balance", "src": []}

    def ends(self, first=FIRST, last=None):
        e = sorted({y["end"] for y in self.rows(OCF) if quarters(y)})
        return [
            x for x in e if label(x) >= first and (last is None or label(x) <= last)
        ]
