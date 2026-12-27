"""Synthetic tests for quarter and aggregation rules."""

import unittest
import calculate
from calculate import Company, ratios, together, base

OCF, FIN = base.OCF, base.FIN


def y(start, end, val, filed, form="10-Q", accn=None):
    return {
        "start": start,
        "end": end,
        "val": val,
        "filed": filed,
        "form": form,
        "fp": "FY" if form == "10-K" else "Q",
        "accn": accn or filed,
    }


CAL = [
    ("2025-01-01", "2025-03-31", "2025-04-20", "10-Q"),
    ("2025-01-01", "2025-06-30", "2025-07-20", "10-Q"),
    ("2025-01-01", "2025-09-30", "2025-10-20", "10-Q"),
    ("2025-01-01", "2025-12-31", "2026-02-01", "10-K"),
    ("2026-01-01", "2026-03-31", "2026-04-20", "10-Q"),
    ("2026-01-01", "2026-06-30", "2026-07-20", "10-Q"),
]
ENDS = [x[1] for x in CAL]


def line(*vals):
    return [
        y(s, e, v, f, form) for (s, e, f, form), v in zip(CAL, vals) if v is not None
    ]


def make(t, read=(), **tags):
    return Company(
        t,
        {
            "facts": {
                "us-gaap": {
                    k: {"units": {"USD": v}}
                    for k, v in {OCF: line(10, 20, 30, 40, 10, 20), **tags}.items()
                }
            }
        },
        read,
    )


REPAY, LEASE, CP = (
    "RepaymentsOfDebtAndCapitalLeaseObligations",
    "FinanceLeasePrincipalPayments",
    "ProceedsFromRepaymentsOfCommercialPaper",
)


class T(unittest.TestCase):
    def test_alphabet_repayment_leaves_the_lease_part_out(self):
        c = make(
            "GOOGL",
            **{
                REPAY: line(100, 150, 200, 300, 50, 60),
                LEASE: line(10, 20, 30, 45, 5, 6),
            },
        )
        self.assertEqual(
            c.quarter("Debt repayments", "2025-12-31")["v"], (300 - 45) - (200 - 30)
        )

    def test_alphabet_without_the_lease_number_is_unchecked_not_zero(self):
        c = make(
            "GOOGL",
            **{
                REPAY: line(100, 150, 200, 300, 50, 60),
                LEASE: line(10, 20, None, 45, 5, 6),
            },
        )
        r = c.quarter("Debt repayments", "2025-12-31")
        self.assertIsNone(r["v"])
        self.assertIn("Unverified", r["how"])

    def row(self, s, e, v, name):
        return {
            "Company": "ORCL",
            "Start": s,
            "End": e,
            "Input key": "Net short-term debt flows",
            "USD million": str(v),
            "Line": name,
            "Document": "x",
        }

    def test_oracle_line_stands_alone_and_a_merged_line_splits_into_nothing(self):
        cap = calculate.CAP
        read = [
            self.row("2025-01-01", "2025-03-31", 7, cap + ", net"),
            self.row(
                "2025-01-01",
                "2025-06-30",
                9,
                "Commercial paper and other short-term financing, net (combined)",
            ),
        ]
        c = make("ORCL", read, **{CP: line(3, None, None, None, None, None)})
        self.assertEqual(
            (
                c.quarter(cap, "2025-03-31")["v"],
                c.quarter("Net short-term debt flows", "2025-03-31")["v"],
            ),
            (7_000_000, 3),
        )
        self.assertIsNone(c.quarter(cap, "2025-06-30")["v"])
        self.assertIsNone(c.quarter("Net short-term debt flows", "2025-06-30")["v"])

    def test_four_quarters_from_year_minus_part_plus_part(self):
        c = make("META", PaymentsOfDividends=line(1, 3, None, 20, None, 8))
        r = c.four("Dividends", ENDS[2:6])
        self.assertEqual(r["v"], 20 - 3 + 8)
        self.assertIn("Full year less", r["how"])

    def test_four_quarters_with_a_hole_stay_empty(self):
        self.assertIsNone(
            make("META", PaymentsOfDividends=line(1, None, None, 20, None, 8)).four(
                "Dividends", ENDS[2:6]
            )["v"]
        )

    def test_total_and_part_come_from_the_same_time(self):
        """Nine months were filed as 90, the year as 120. A year later the nine months became 86 and the year was never filed again: the last quarter is 30, not 34."""
        tag = "PaymentsForRepurchaseOfCommonStock"
        c = make(
            "META",
            **{
                tag: line(30, 60, 90, 120, None, None)
                + [y("2025-01-01", "2025-09-30", 86, "2026-10-20")]
            },
        )
        self.assertEqual(c.quarter("Buybacks", "2025-12-31")["v"], 30)
        self.assertEqual(c.quarter("Buybacks", "2025-09-30")["v"], 26)

    def test_new_finance_leases_of_a_zero_year_are_zero_each_quarter(self):
        self.assertEqual(
            make("ORCL", **{base.FL: line(None, None, None, 0, None, None)}).quarter(
                "Finance lease additions", "2025-06-30"
            )["v"],
            0,
        )

    def test_missing_lease_is_not_zero(self):
        d = lambda f, l: {
            "OCF": {"v": 100},
            "Capex": {"v": 50},
            "Finance lease additions": {"v": f},
            "Operating lease additions": {"v": l},
        }
        self.assertEqual(ratios(d(10, 20)), {"only": 0.5, "also": 0.8, "least": 0.7})
        self.assertIsNone(ratios(d(None, 20))["also"])
        r = together({"A": d(10, 20), "B": d(None, None)}, ["A", "B"])
        self.assertEqual(
            (r["full"], r["only_full"], r["also_full"], r["only"]),
            (["A"], 0.5, 0.8, 0.5),
        )


if __name__ == "__main__":
    unittest.main()
