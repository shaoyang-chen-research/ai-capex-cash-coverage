"""Offline integration checks for this snapshot."""

import csv, hashlib, json, re, unittest
from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as ET

D = Path(__file__).resolve().parents[1] / "data"


def rows(f):
    with (D / f).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


class Snapshot(unittest.TestCase):
    def test_inputs(self):
        items = rows("raw/sources.csv")
        self.assertEqual(len(items), 5)
        for x in items:
            b = (D / "raw" / x["file"]).read_bytes()
            self.assertEqual(len(b), int(x["bytes"]))
            self.assertEqual(hashlib.sha256(b).hexdigest(), x["sha256"])

    def test_accessions(self):
        known = {x["Accession"] for x in rows("filings.csv")}
        for f in [
            "cells.csv",
            "totals.csv",
            "window_inputs.csv",
            "financing_check.csv",
            "uncommenced.csv",
            "supplemental_links.csv",
        ]:
            self.assertFalse(
                set(re.findall(r"\d{10}-\d{2}-\d{6}", (D / f).read_text())) - known
            )
        self.assertEqual(len(rows("supplemental.csv")), 37)
        self.assertEqual(
            Counter(x["Evidence status"] for x in rows("uncommenced.csv")),
            {
                "Primary checked": 40,
                "Secondary - original unverified": 18,
                "Unavailable": 3,
            },
        )

    def test_financing(self):
        lines = rows("financing_check.csv")
        self.assertEqual(len({(x["Company"], x["YTD through"]) for x in lines}), 61)
        self.assertTrue(all(int(x["Residual USD"]) == 0 for x in lines))

    def test_cells(self):
        cells = rows("cells.csv")
        self.assertEqual((len(cells), sum(x["USD"] == "" for x in cells)), (967, 86))
        q = {(x["Company"], x["Quarter"], x["Item"]): x["USD"] for x in cells}
        self.assertEqual(q["GOOGL", "2025Q4", "Buybacks"], "5499000000")
        self.assertEqual(q["GOOGL", "2023Q4", "Debt repayments"], "")
        for period in ["2023Q4", "2024Q1", "2024Q2"]:
            self.assertEqual(q["ORCL", period, "Finance lease additions"], "0")

    def test_rolling(self):
        data = json.loads((D / "results.json").read_text())
        windows = rows("rolling.csv")
        self.assertEqual(len(windows), 9)
        for i, x in enumerate(windows):

            def total(k):
                return sum(
                    q[k]
                    for t in ["MSFT", "GOOGL", "AMZN", "META"]
                    for q in list(data[t]["quarters"].values())[i : i + 4]
                )

            self.assertEqual(
                x["Four companies capex / OCF"],
                format(total("Capex") / total("OCF"), ".1%"),
            )

    def test_release(self):
        for line in (D / "reference.sha256").read_text().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(
                hashlib.sha256((D / name).read_bytes()).hexdigest(), digest, name
            )
        report = D.parent / "report"
        ET.parse(report / "trend.svg")
        for url in re.findall(
            r'(?:href|src)="([^"]+)"', (report / "index.html").read_text()
        ):
            self.assertTrue((report / url).is_file(), url)
