# Online Retail Sales Analytics (Oracle SQL + Python)

Analysis of 541,909 online retail transactions from December 2010 to 9 December 2011.

## Questions answered
- How much revenue did the business make, and how did it change by month?
- Which countries and products bring in the most revenue?
- How many customers buy more than once?
- How good is the data (duplicates, missing values, cancellations)?

## Key results
| Metric | Value |
|---|---|
| Valid sales revenue (before cancellations) | £10,642,110.80 |
| Net revenue (after cancellations and returns) | £9,748,131.07 |
| Distinct sales invoices | 19,960 |
| Average order value | £533.17 |
| Identified customers | 4,338 |
| Repeat customers | 2,845 (about 66%) |
| Exact duplicate rows removed | 5,268 |

- The United Kingdom contributes 84.6% of sales revenue.
- November 2011 was the strongest month (about £1.50M).
- December 2011 has only 9 days of data, so do not compare it with full months.

![Monthly revenue](images/monthly_revenue.png)
![Top countries](images/top_countries.png)

## Cleaning rules
1. Convert text columns to numbers and dates.
2. Remove exact duplicate rows.
3. A valid sale is not a cancellation (invoice starting with "C"), has quantity > 0 and unit price > 0.
4. Postage and manual entries (DOT, POST, M) are left out of the product ranking only.

## Limitations
- Sales revenue includes some large orders that were later cancelled (for example "PAPER CRAFT, LITTLE BIRDIE"), so also look at net revenue.
- 135,037 rows have no CustomerID, so customer analysis covers identified customers only.

## Folders
- `sql/` Oracle SQL script
- `scripts/` Python script that creates the CSVs and charts
- `outputs/` summary CSV files
- `images/` charts
- `data/` raw dataset (zipped)

## How to run
**Python:** `pip install pandas matplotlib`, then `python scripts/make_outputs.py` from the project folder.

**Oracle SQL Developer (12.2 or later):**
1. Unzip `data/online_retail.zip`.
2. In `sql/online_retail_analytics_oracle.sql`, run the `CREATE TABLE online_retail_stg` statement.
3. Right-click the table, choose Import Data, and map the 8 columns in order.
4. Run the rest of the script.

## Data source
Online Retail dataset, UCI Machine Learning Repository (CC BY 4.0).
