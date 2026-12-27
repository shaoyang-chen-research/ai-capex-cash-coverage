# Checks, corrections and unresolved evidence

## What was independent?

Claude (Opus 5.6) defined the measures, collected inputs, transcribed disclosures and produced the analysis. Grok critiqued the definitions. Codex / ChatGPT independently recomputed from the supplied SEC snapshot and initial rules without seeing the first results or the full supplemental lines. The study recorded revised rules at 20:18 Toronto time on 26 December 2026 and three runs at 20:20–20:22 before opening the independent results. Two further corrections followed at 20:24. Codex prepared this English release and reran the calculations offline.

The comparison counts below were recounted from the archived comparison. This release reproduces the final calculation. The blind calculation and its earlier inputs are historical checks, outside the rerun.

**Under the first definitions, 653 of 658 jointly numeric cells matched.** The five differences all concern Oracle net short-term borrowing. The original calculation included a capex-related line missing from the independent package. Separating it resolves all five differences. Amounts below are USD millions.

| Quarter label | Original | Independent and final debt flow | Separate financing |
|---|---:|---:|---:|
| 2025Q2 | 3,707 | 2,285 | 1,422 |
| 2025Q3 | 1,720 | −238 | 1,958 |
| 2025Q4 | −834 | −74 | −760 |
| 2026Q3 | −830 | 0 | −830 |
| 2026Q4 | 4,839 | 0 | 4,839 |

Another 18 cells had a number on only one side. The original had 15 (four Alphabet equity cells and 11 Oracle cells) where missing documents prevented independent zero checks. The independent calculation correctly filled three Oracle finance lease additions for 2023Q4 through 2024Q2 from an annual zero.

**Against the final definitions, 648 of 660 jointly numeric cells matched.** Eleven differences remove Alphabet finance lease principal from repayments. Its 2023Q4 split remains unverified. The twelfth corrects a buyback error shared by both calculations. The original agreement rate does not measure final-version validation.

## Reconciliation and mistakes

- [All 61 fiscal YTD sections](data/financing_check.csv) have a zero-dollar residual. Take net financing cash flow less the signed lines in LINES from the same accession, then subtract signed supplemental amounts for that company and period. The latter can come from another document. This tests arithmetic, not the completeness of offsetting items.
- Alphabet employee-stock payments and Amazon financing-obligation principal were initially incomplete. Eighteen additional source rows closed the remaining gaps across twelve quarters each. Both lines stay outside net debt flows. Two blank Alphabet equity cells were incorrectly treated as zero in the first aggregate. Reconciliation later supported both zeros. The total was right by accident.
- Oracle's $4,068 million residual included $59 million of employee stock proceeds. The original claim that these proceeds were absent from structured facts was wrong. Codex found a different tag. The offline snapshot confirms ProceedsFromIssuanceOfSharesUnderIncentiveAndShareBasedCompensationPlans for 0001193125-26-497485. The reconciliation uses a supplemental line once. Capex-related financing was $4,009 million for six months and $4,009 − (−$830) = $4,839 million for the second quarter alone. The latest four-quarter figure is $3,345 − $1,198 + $4,009 = $6,156 million. Four reports did not explain the classification. A separate five-year supplier agreement with zero closing balance did not establish a link.
- An early check omitted prior quarters when testing 2023Q4 and flagged over 40 apparent errors. Correcting the subtraction left five revision or rounding differences. Meta dividend tags differed by $1–10 million. The cash flow statement controls.
- An early lease tally claimed 57 of 60 by counting Oracle's extra quarter. The corrected count then was 56 of 60. A combined $1.3 trillion statement relied partly on secondary figures and was withdrawn. The latest four-company figure is $1,015.8 billion, with Oracle's $263.0 billion separate.
- The historical debt cross-check found net borrowing less changes in debt balances of −123, −477, +203, −19 and −50 million for Microsoft, Alphabet, Amazon, Meta and Oracle respectively. Including Oracle's separate financing would give +6,106 million. Balance changes do not establish financing type. This diagnostic was not independently rerun.

## Revised filings

| Item (USD millions) | Used | Rejected | Basis |
|---|---:|---:|---|
| Alphabet 2023Q4 finance lease liability | 1,666 | 1,746 | Later 10-K filed 2025-02-05. Reason unverified. |
| Alphabet 2025Q2 buybacks | 13,238 | 13,638 | $400 million moved to other financing in the later comparison. |
| Alphabet 2025Q4 buybacks | 5,499 | 5,899 | Both initial calculations mixed vintages. Annual 45,709 less contemporaneous nine months 40,210 agrees with the quarterly release as recorded. |
| Meta 2023Q4 capex | 7,592 | 7,665 | Both annual and nine-month values were revised. Use both updates. |

For the buyback correction search [cells.csv](data/cells.csv) for 0001652044-26-000018 and 0001652044-25-000091. The corrected quarter does not change the coverage ratio.

## Release verification

The five Company Facts files matched the supplied SHA-256 manifest. The offline run matched the archived final summary in **54 of 54 fields** across six rows and nine columns after translating labels. This includes 34 numeric fields, with the matched-sample comparison stored separately as text containing two percentages. All 967 quarter values (881 populated and 86 blank), 214 four-quarter entries (190 populated and 24 blank), 61 financing residuals and the unrounded JSON matched. The other five display tables matched too. The release tests check the frozen files and arithmetic. Acquisition requires network access and was not rerun.

## Evidence limits

- Search [filings.csv](data/filings.csv) by accession for SEC links. Its report dates come from the submissions snapshot. Some older entries use Company Facts filing metadata alone and leave report dates blank. [Window inputs](data/window_inputs.csv) show the opening cash balances and the components of every rolling ratio. Derived net borrowing uses the component rows in the same window.
- [Supplemental links](data/supplemental_links.csv) match the 37 data rows by issuer and document period. Earnings releases point to candidate Item 2.02 8-Ks by filing window. These are navigation aids. The document URLs in [supplemental.csv](data/supplemental.csv) are the recorded sources, including an Oracle release hosted by a third party. A blank input key means reconciliation only. Oracle's short-term input key routes the lines to the separation rule.
- Lease evidence labels describe the original review. The 18 secondary amounts remain unverified. Amazon's 2023, 2024 and 2025 year-ends are blank. Two Amazon rows lack recorded accessions. The index matches 2023Q4 to 0001018724-24-000008 and 2024Q1 to 0001018724-24-000083 by period only. The latter amount comes from the company PDF. Page numbers may vary by copy. Meta's 2026Q1 amount is a reading of the document, not a verbatim quotation. Alphabet's 2026Q2 scope excludes a separate short-term lease of about $5.8 billion.
