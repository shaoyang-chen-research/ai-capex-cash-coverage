# Did operating cash flow cover capital spending?

[Shaoyang Chen](https://www.linkedin.com/in/shaoyangchen) · 26 December 2026 · [Report](report/index.html) · [Method](METHOD.md) · [Checks and corrections](CHECKS.md)

**Yes for Microsoft, Alphabet and Meta. No for Amazon and Oracle.** Over the four quarters through September 2026, the first four companies together spent $615.355 billion of $676.816 billion in operating cash flow (OCF). Their capex share rose from 47.1% to 90.9% across nine overlapping windows. Oracle reports one month earlier in each calendar quarter and has one more quarter available. It stands alone.

![Trailing four-quarter capex as a percentage of OCF for Microsoft, Alphabet, Amazon and Meta, by ending quarter](report/trend.svg)

USD billions, rounded after calculation. Positive differences indicate cash left before other uses. The last column adds both finance and operating lease additions to capex before dividing by OCF.

| Company | Through | OCF | Cash capex | OCF less capex | Capex / OCF | Including leases |
|---|---|---:|---:|---:|---:|---:|
| Microsoft | Sep 2026 | 195.9 | 135.9 | 60.0 | 69% | 85% |
| Alphabet | Sep 2026 | 179.6 | 159.8 | 19.7 | 89% | 96% |
| Amazon | Sep 2026 | 168.3 | 215.2 | −46.9 | 128% | 147% |
| Meta | Sep 2026 | 133.1 | 104.4 | 28.6 | 78% | Missing |
| **Four companies** | Sep 2026 | **676.8** | **615.4** | **61.5** | **91%** | Incomplete |
| Oracle | Nov 2026 | 51.3 | 94.5 | −43.2 | 184% | 246% |

For **Microsoft, Alphabet and Amazon together**, the latest ratio rises from **94.0% to 107.6%** when leases are included. These are two measures of the same period. Lease additions represent noncash commitments. The [rolling table](data/rolling.csv) names the companies available in each window.

## Check a number by hand

1. Find MSFT, 2026Q3, Capex in [cells.csv](data/cells.csv). Microsoft's fiscal year starts in July. July through September is already one quarter.
2. Open [MSFT.facts.json](data/raw/MSFT.facts.json) locally. Under facts → us-gaap → PaymentsToAcquirePropertyPlantAndEquipment → units → USD, find accession **0001193125-26-436133**, start 2026-07-01, end 2026-09-30. The value is **39,367,000,000** dollars. The [filing index](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/0001193125-26-436133-index.html) is an optional online check.
3. Add the preceding three quarter values to that amount. Compare MSFT / Latest / Capex in [totals.csv](data/totals.csv), then divide by a billion and round to one decimal for [summary.csv](data/summary.csv). The dates in that table are quarter ends.

## Reproduce offline

Run from this directory. Tested with Python 3.13.11. The scripts use the standard library. They overwrite generated tables and the report. The reference hashes stay fixed.

```sh
python3 -B src/calculate.py data/raw data/supplemental.csv data
python3 -B src/publish.py data/results.json data
python3 -B src/report.py
python3 -B -m unittest discover -s src -v
```

936 distinct filed values from 60 SEC filings feed the cells. The count comes from the Evidence column of [cells.csv](data/cells.csv), taking each tag, period, value and accession once. A further 26 zero entries, where a filing has no such line, are not counted. Five Oracle entries come from earnings releases.

The five Company Facts snapshots and two transcribed inputs are included. Acquisition requires network access and was not rerun. The optional fetch script takes a new directory and a caller-supplied SEC contact User-Agent. New filings can revise old periods. The calculations and manual inputs target this snapshot.

## Limits and open checks

- **Company-wide capex is not AI spending.** It also covers warehouses and offices. Equipment delivered before payment can depress measured cash capex. Cash is pooled across uses including acquisitions, dividends and buybacks. Borrowing cannot be assigned to specific projects.
- Meta lacks quarterly lease additions from 2025 onward. Its 2025 annual comparison is 60% versus 67%. Oracle's $6.2 billion of capex-related financing remains unclassified. Its public equity proceeds are a lower bound.
- [Uncommenced leases](data/uncommenced.csv) include 40 primary checks from the original study, 18 secondary observations with originals unverified and three missing Amazon year-ends. The five latest observations have primary checks. These future payments enter neither ratio.
- The offline rerun did not reopen source documents for the 37 [supplemental lines](data/supplemental.csv) or 58 lease amounts. Filing matches and arithmetic cannot validate transcription. See [evidence limits](CHECKS.md). This study makes no forecasts or investment recommendations.
