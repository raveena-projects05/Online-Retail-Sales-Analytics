"""Rebuild the summary CSVs and charts from data/online_retail.zip.
Run from the project folder: python scripts/make_outputs.py"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = pd.read_csv("data/online_retail.zip", encoding="latin1", dtype=str)
original = len(d)
for c in d.columns:
    d[c] = d[c].str.strip().replace("", pd.NA)
for c in ["Quantity", "UnitPrice", "CustomerID"]:
    d[c] = pd.to_numeric(d[c])
d["InvoiceDate"] = pd.to_datetime(d["InvoiceDate"], format="%Y-%m-%d %H:%M:%S")
d = d.drop_duplicates()
d["Revenue"] = d.Quantity * d.UnitPrice
cancel = d.InvoiceNo.str.upper().str.startswith("C")
s = d[~cancel & (d.Quantity > 0) & (d.UnitPrice > 0)].copy()
s["YearMonth"] = s.InvoiceDate.dt.strftime("%Y-%m")

def summary(frame, key):
    return frame.groupby(key).agg(Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"), Units=("Quantity", "sum"))

def save(t, name):
    t.round(2).to_csv(f"outputs/{name}.csv")

monthly = summary(s, "YearMonth")
country = summary(s, "Country").sort_values("Revenue", ascending=False)
country["RevenueSharePct"] = country.Revenue / s.Revenue.sum() * 100
goods = s[~s.StockCode.str.upper().isin(["DOT", "POST", "M"])]
products = summary(goods, "StockCode")
products.insert(0, "Description", goods.groupby("StockCode").Description.max())
save(monthly, "monthly_sales")
save(country, "country_sales")
save(products.nlargest(20, "Revenue"), "top_20_products")
save(summary(s.dropna(subset=["CustomerID"]).astype({"CustomerID": int}),
             "CustomerID").nlargest(20, "Revenue"), "top_20_customers")

per_customer = s.dropna(subset=["CustomerID"]).groupby("CustomerID").InvoiceNo.nunique()
kpis = {
    "Original rows": original,
    "Exact duplicate rows": original - len(d),
    "Rows after deduplication": len(d),
    "Missing CustomerID": d.CustomerID.isna().sum(),
    "Missing Description": d.Description.isna().sum(),
    "Cancellation rows": cancel.sum(),
    "Return rows (negative quantity, non-cancellation)": (~cancel & (d.Quantity < 0)).sum(),
    "Non-positive UnitPrice rows": (d.UnitPrice <= 0).sum(),
    "Valid sales rows": len(s),
    "Valid sales revenue": round(s.Revenue.sum(), 2),
    "Net revenue after cancellations and returns": round(d[d.UnitPrice > 0].Revenue.sum(), 2),
    "Distinct valid invoices": s.InvoiceNo.nunique(),
    "Units sold": int(s.Quantity.sum()),
    "Identified customers": len(per_customer),
    "Repeat customers": (per_customer > 1).sum(),
    "One-time customers": (per_customer == 1).sum(),
    "Average order value": round(s.Revenue.sum() / s.InvoiceNo.nunique(), 2),
}
pd.Series(kpis, name="Value", dtype=object).rename_axis("Metric").to_csv("outputs/data_quality_and_kpis.csv")

plt.figure(figsize=(11, 5))
plt.plot(monthly.index, monthly.Revenue / 1000, marker="o")
plt.title("Monthly revenue (Dec 2011 covers 1-9 Dec only)")
plt.ylabel("Revenue (GBP thousands)"); plt.xticks(rotation=45); plt.ylim(0)
plt.tight_layout(); plt.savefig("images/monthly_revenue.png", dpi=150); plt.close()

top = country.head(10).iloc[::-1]
plt.figure(figsize=(10, 5))
plt.barh(top.index, top.Revenue / 1000)
plt.title("Top 10 countries by revenue"); plt.xlabel("Revenue (GBP thousands)")
plt.tight_layout(); plt.savefig("images/top_countries.png", dpi=150); plt.close()
