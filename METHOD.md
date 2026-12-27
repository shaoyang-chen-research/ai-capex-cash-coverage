# Measurement and decision history

## Calculation

The snapshot covers 2023Q4 through 2026Q3 plus Oracle's quarter ending November 2026. Use USD facts from 10-Q, 10-K and amendments. The latest filing date wins for the exact period, then accession and tag priority. See [the company tag and sign maps](src/base.py). Earnings releases and company copies supplement gaps separately. The selection excludes structured 8-K facts.

Fiscal starts come from annual OCF periods and the next year's first day. A whole quarter is approximated by 91.3 days with six days of tolerance for each tested span of one to four quarters. Microsoft ends its year in June. Oracle ends in May. Its February, May, August and November quarter ends receive Q1 through Q4 labels for lookup by overlapping months. Oracle uses its own actual dates for totals.

Subtract previous year-to-date (YTD) from current YTD within one fiscal year. Fiscal Q1 uses YTD directly. Use an explicitly filed quarter if subtraction is unavailable. For revised comparatives, check the earlier YTD as known when the larger total was filed. Sum four quarters when possible. Otherwise use a reported full year or full year less prior YTD plus current YTD. Leave unresolved inputs blank. The exceptions for proven zeros and bounded equity appear below.

OCF uses NetCashProvidedByUsedInOperatingActivities. Cash capex uses gross payments for property, plant and equipment before incentives or disposals. Amazon uses PaymentsToAcquireProductiveAssets first. The group ratio divides summed capex by summed OCF. The wider numerator adds right-of-use assets obtained for new finance and operating lease liabilities. It excludes repayments and signed leases awaiting commencement. Operating rent already affects OCF. For closing lease liabilities use the reported total or both current and noncurrent portions.

[Results](data/results.json) store dollars and fractional ratios. In Ratios, only means cash capex divided by OCF and also includes both additions. The auxiliary least field adds operating leases alone and is unused in the headline. Group full lists the matched sample. [Quarterly](data/quarterly.csv), [funding](data/funding.csv), [finance leases](data/finance_leases.csv) and [advance adjustments](data/advances.csv) display USD billions. Equity “None” means no public issuance counted in the study. Employee plans are outside that measure.

## Dated decisions

All times are Toronto local time on 26 December 2026. The initial definitions preceded retrieval. Entries at the same time record separate decisions. Later entries govern where rules changed.

| Time | Decision | Reason |
|---|---|---|
| 20:04 | Add common and preferred proceeds separately for Alphabet and Oracle. | Debt and leases missed significant equity funding. |
| 20:04 | Reconcile every financing line to the reported total. | Detect lines absent from structured facts. |
| 20:04 | Allow zero for a nonnegative flow covered by a longer same-year zero, or an omitted financing line when the rest reconciles exactly. | Silence alone gives no amount. Offsetting omissions remain possible. |
| 20:06 | Capture Oracle's capex-related financing from company documents, initially under short-term flows. | It explained a reconciliation gap. |
| 20:06 | Use Oracle's public common-stock tag only for filings from September 2026. | Earlier filings combined employee and public sales. |
| 20:06 | Use Meta's cash-flow dividend tag only. | The note differed from the statement. |
| 20:06 | Compare latest and contemporaneous quarter arithmetic. | Detect revisions and changed tag meanings. |
| 20:07 | Show Oracle customer deposits separately. | They increase OCF before delivery. |
| 20:07 | Keep Alphabet's combined repayment line for statement checks and avoid adding finance principal again. | The tag already includes it. |
| 20:07 | Use issuer copies, public copies and labeled secondary data for uncommenced leases. | Direct filing text access was limited and structured facts insufficient. |
| 20:18 | Exclude Oracle from the group and use its latest four fiscal quarters. | Its periods are offset. |
| 20:18 | Net borrowing equals debt proceeds less principal plus net short-term debt flows, or short-term proceeds less repayments. Remove Alphabet finance principal from combined repayments. Track additions, principal and closing lease debt separately. | Isolate debt. Leave inseparable quarters unverified. |
| 20:18 | Separate Oracle capex-related financing from debt. | The cash flow line on page 5 lacked a note identifying its nature. |
| 20:18 | Add the wider ratio and a cash comparator on identical complete samples. Initially consider a Meta lower bound using operating leases. | Cash purchases alone omit leased capacity. |
| 20:18 | Show debt, equity, lease additions and change in cash plus short-term securities. Exclude restricted cash and long-term holdings. | Liquidity may absorb funding or finance a shortfall. |
| 20:18 | Use four-quarter headline and chart windows with the annual bridge above. | Reduce payment timing effects without imputing missing quarters. |
| 20:18 | Put changes in deferred revenue and Oracle deposits in a separate sensitivity table. | The lines differ in scope. Meta has no corresponding cash flow line. |
| 20:18 | Flag unpaid equipment. | Cash payment can lag delivery. |
| 20:18 | Restrict conclusions to issuer or issuer-linked primary lease evidence. Identify secondary entries separately, using hollow markers if plotted. | Secondary entries lack primary confirmation. The published trend plots cash ratios only. |
| 20:22 | Drop the Meta lower bound and show FY 2025 separately. | Both quarterly lease series were missing. |
| 20:22 | Report Oracle common issuance of at least $29,786 million. | December 2025 through May 2026 combined employee and public sales of $141 million. At most that much is omitted. |
| 20:22 | Complete Alphabet employee-stock net payments and Amazon financing-obligation principal across all quarters for reconciliation only. | Partial coverage left unexplained residuals. |
| 20:24 | Extend the longer-period zero rule to finance lease additions. | Oracle's annual zero resolves three missing nonnegative flows. |
| 20:24 | Use the prior YTD available at the total's filing date when later revisions distort subtraction. | Alphabet's unchanged annual buyback total conflicted with revised nine-month data. The correction was logged by 20:26. |
