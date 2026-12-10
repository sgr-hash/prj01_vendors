# 07. City Vendor Payments Audit (Chicago Open Data)

| | |
|---|---|
| Domain | Accounts payable, internal audit |
| APIs | 2 datasets on 1 platform (City of Chicago: Payments and Contracts) |
| Key needed | No (a free app token is optional and raises the limits) |
| Checked live | 2026-11-30 |

## Your client

The internal-audit team of a city finance office. They want to know who the city pays, whether payments stay within the contracts behind them, and whether anything looks like it was paid twice.

## Background

When a city buys something, it usually signs a contract for an agreed amount and then makes payments against it over time. Contracts get changed (each change is a "revision" that adds or removes money). Some payments have no contract at all; Chicago calls these direct vouchers and marks them `DV`. Chicago publishes both lists.

## The API

Both datasets use the same Socrata open-data API.

| | |
|---|---|
| Payments | `https://data.cityofchicago.org/resource/s4vu-giwb.json` |
| Contracts | `https://data.cityofchicago.org/resource/rsxa-ify5.json` |
| Docs | <https://dev.socrata.com/foundry/data.cityofchicago.org/s4vu-giwb>, <https://dev.socrata.com/foundry/data.cityofchicago.org/rsxa-ify5> |
| Query language | <https://dev.socrata.com/docs/queries/> (`$select`, `$where`, `$order`, `$limit`, `$offset`) |
| Sign-in | None |
| Format | JSON (a plain list of records) |
| Paging | `$limit` and `$offset`, with a fixed `$order` so pages do not overlap. The default limit is only 1,000 rows. |

Example requests

```
https://data.cityofchicago.org/resource/s4vu-giwb.json?$where=check_date like '%/2025'&$order=voucher_number&$limit=50000&$offset=0
https://data.cityofchicago.org/resource/rsxa-ify5.json?$where=approval_date >= '2018-01-01T00:00:00'&$order=purchase_order_contract_number,revision_number&$limit=50000
```

What raw records look like

```json
{"voucher_number": "PV84248442063", "amount": "45111.74", "check_date": "01/17/2025",
 "department_name": "CHICAGO DEPARTMENT OF TRANSPORTATION",
 "contract_number": "176643", "vendor_name": "MOORE LANDSCAPES LLC"}
```

```json
{"purchase_order_contract_number": "197590", "revision_number": "2",
 "contract_type": "DELEGATE AGENCY", "approval_date": "2023-01-03T00:00:00.000",
 "department": "DEPARTMENT OF FAMILY AND SUPPORT SERVICES",
 "vendor_name": "ASPIRA, INC. OF ILLINOIS", "vendor_id": "40445015H",
 "zip": "60647", "award_amount": "-634.2"}
```

## Suggested scope

The whole payments dataset (491,244 rows) and every contract (189,300 rows covering 90,693 contracts, 1993 to today). Do not filter payments to "rows with a full date": that would drop every contract payment made before 2025.

## Business questions

| # | Question | What has to happen first |
|---|---|---|
| 1 | Who are the top vendors by total paid each year? | Merge spelling variants of the same vendor, parse the two date shapes, sum by year. |
| 2 | How much is paid with no contract behind it each year, compared with payments under a contract? | Classify `contract_number` (contract, `DV`, other) and combine dated rows with yearly totals. A split by department is not possible: direct vouchers carry no department. |
| 3 | For each contract, how does the total paid compare with the total awarded? Which are over or close to the limit? | Sum the revisions to get each contract's value, sum its payments, join the two datasets on contract number. |
| 4 | Which payments look like possible duplicates (same vendor, same amount, same or nearby date)? | Dated rows only. Clean vendor names, real dates and numeric amounts, plus a rule for what counts as "the same". A loose rule flags thousands of ordinary payments. |
| 5 | How does spending move month by month, and is there a year-end spike? | Dated rows only. Yearly totals cannot be placed in a month, so a complete monthly picture exists only for 2025 and 2026. |
| 6 | Which departments spend the most under contract, and across how many different vendors? | One name per department (43 spellings in the data), one name per vendor, distinct counts. Take the department from the contracts data when the payment has none. |
| 7 | Which contracts have been revised the most, and how much did the revisions add to the original value? | Order revisions within each contract, separate the first row from the later ones. |
| 8 | What share of payments goes to vendors outside Illinois? | Take the vendor's state from the contracts data and standardize ZIP codes. Direct vouchers have no contract to look up. |
| 9 | Which payments are dated on a day the city's offices were closed, how much money do they add up to, and which vendors received them? | Dated rows only: yearly totals have no day and cannot be checked. Turn check dates into real dates and look them up in the business calendar API. |
| 10 | Is more money paid in the last five business days of each fiscal month than in the rest of the month, and is the effect bigger at quarter end and at the end of the fiscal year (June)? | Dated rows only (2025 and 2026). From the calendar's business-day number and each month's count of business days, work out how many business days are left in the month, then compare average daily totals. |
