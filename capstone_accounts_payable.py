import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Initial inspection notes — before cleaning
# - The raw file has 5,000 rows and 8 columns.
# - Column names use capital letters and spaces.
# - Invoice Date has 29 missing values.
# - Department has 103 missing values.
# - Days To Pay has 96 missing values.
# - Amount is stored as text with dollar signs and commas.
# - Expense Category has inconsistent capitalization and spacing,
#   plus misspellings such as "office suplies" and "Sofware".
# - There are 40 exact duplicate rows.
# - Days To Pay had three values of 9999, far above the median of 29.
#   I treated these as impossible placeholders and changed them to missing
#   instead of counting them as real payment times.
# - Negative amounts represent credit memos, so they have meaning
#   and should not be treated automatically as errors.

DATA_FILE = "data/capstone_accounting.csv"
df = pd.read_csv(DATA_FILE)

print("Rows and columns:", df.shape)
print("\nFirst five rows:")
print(df.head())

print("\nColumn names:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nColumn types and non-missing counts:")
df.info()

print("\nExpense category values:")
print(df["Expense Category"].value_counts(dropna=False))

print("\nExample Amount values:")
print(df["Amount"].head(10).tolist())

print("\nExact duplicate rows:", df.duplicated().sum())

print("\nSummary:")
print(df.describe(include="all"))

# Standardize column names for consistent use in the analysis.
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

print("\nColumn names after standardizing:")
print(df.columns.tolist())

# Remove exact duplicate invoice records so they are not counted twice.
rows_before = len(df)
df = df.drop_duplicates()
rows_removed = rows_before - len(df)

print(f"\nExact duplicate rows removed: {rows_removed}")
print("Rows after removing duplicates:", len(df))

# Standardize category capitalization and spacing.
df["expense_category"] = df["expense_category"].str.strip().str.title()

# Correct the misspellings found during inspection.
df["expense_category"] = df["expense_category"].replace({
    "Office Suplies": "Office Supplies",
    "Sofware": "Software"
})

print("\nExpense categories after cleaning:")
print(df["expense_category"].value_counts())

# Remove currency symbols and commas so amounts can be used in calculations.
# Keep negative amounts because they represent credit memos.
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False)
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

print("\nAmount data type:", df["amount"].dtype)
print("Amounts that could not be converted:", df["amount"].isna().sum())
print("Negative credit memo rows:", (df["amount"] < 0).sum())

# Parse dates; unparseable values become NaT.
# Keep missing dates instead of inventing dates.
raw_invoice_dates = df["invoice_date"].copy()
missing_dates_before = raw_invoice_dates.isna().sum()

df["invoice_date"] = pd.to_datetime(
    raw_invoice_dates,
    errors="coerce",
    format="mixed"
)

invalid_dates = df["invoice_date"].isna().sum() - missing_dates_before
print("\nMissing invoice dates:", missing_dates_before)
print("Nonblank invoice dates that could not be parsed:", invalid_dates)

# Keep unavailable payment times missing rather than inventing values.
# Treat 9999 as an impossible placeholder and mark it missing.
missing_days_before = df["days_to_pay"].isna().sum()
placeholder_days = (df["days_to_pay"] == 9999).sum()

df["days_to_pay"] = df["days_to_pay"].replace(9999, float("nan"))

print("\nMissing Days To Pay before placeholder cleanup:", missing_days_before)
print("9999 placeholder values changed:", placeholder_days)
print("Missing Days To Pay after cleanup:", df["days_to_pay"].isna().sum())

# Keep invoices with a missing department and label that value clearly.
missing_departments_before = df["department"].isna().sum()
df["department"] = df["department"].fillna("Unknown")
print("\nMissing departments labeled Unknown:", missing_departments_before)

# Save the cleaned data for later analysis.
df.to_csv("data/clean_data.csv", index=False)

print("\nCleaned dataset shape:", df.shape)
print("\nMissing values after cleaning:")
print(df.isna().sum())

# Question 1: Department amounts by expense category
department_category = df.pivot_table(
    index="department",
    columns="expense_category",
    values="amount",
    aggfunc="sum",
    fill_value=0
)

# Sort departments by their total net invoice amount.
department_order = department_category.sum(axis=1).sort_values(
    ascending=False
).index
department_category = department_category.loc[department_order]

print("\nNet invoice amounts by department and expense category:")
print(department_category.round(2))

print("\nTotal net invoice amount by department:")
print(department_category.sum(axis=1).sort_values(ascending=False).round(2))

ax = department_category.plot(
    kind="bar",
    stacked=True,
    figsize=(12, 6)
)
ax.set_title("Net Invoice Amount by Department and Expense Category")
ax.set_xlabel("Department")
ax.set_ylabel("Net Invoice Amount ($)")
ax.tick_params(axis="x", labelrotation=35)
ax.legend(title="Expense Category", bbox_to_anchor=(1.02, 1), loc="upper left")
ax.yaxis.set_major_formatter(
    FuncFormatter(lambda value, _: f"${value / 1_000_000:.1f}M")
)

plt.tight_layout()
plt.savefig(
    "charts/department_spending_by_category.png",
    dpi=150,
    bbox_inches="tight"
)
plt.show()

# Question 2: Net invoice amount by month
monthly_spending = (
    df.groupby(df["invoice_date"].dt.month)["amount"]
    .sum()
    .reindex(range(1, 13), fill_value=0)
)

monthly_spending.index = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

print("\nNet invoice amount by month:")
print(monthly_spending.round(2))

ax = monthly_spending.plot(kind="bar", figsize=(10, 5))
ax.set_title("Net Invoice Amount by Month")
ax.set_xlabel("Invoice Month")
ax.set_ylabel("Net Invoice Amount ($)")
ax.yaxis.set_major_formatter(
    FuncFormatter(lambda value, _: f"${value / 1_000_000:.1f}M")
)

plt.tight_layout()
plt.savefig("charts/monthly_spending.png", dpi=150, bbox_inches="tight")
plt.show()

# Question 3: Percentage of invoices paid late by month
late_data = df.dropna(subset=["invoice_date", "days_to_pay"]).copy()

late_data["term_days"] = pd.to_numeric(
    late_data["payment_terms"].str.extract(r"(\d+)")[0],
    errors="coerce"
)
late_data = late_data.dropna(subset=["term_days"])

late_data["is_late"] = late_data["days_to_pay"] > late_data["term_days"]

late_percentage = (
    late_data.groupby(late_data["invoice_date"].dt.month)["is_late"]
    .mean()
    .mul(100)
    .reindex(range(1, 13))
)

late_percentage.index = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

print("\nPercentage of invoices paid late by month:")
print(late_percentage.round(2))

ax = late_percentage.plot(kind="bar", figsize=(10, 5))
ax.set_title("Percentage of Invoices Paid Late by Month")
ax.set_xlabel("Invoice Month")
ax.set_ylabel("Invoices Paid Late (%)")
ax.yaxis.set_major_formatter(
    FuncFormatter(lambda value, _: f"{value:.0f}%")
)

plt.tight_layout()
plt.savefig(
    "charts/late_invoice_percentage_by_month.png",
    dpi=150,
    bbox_inches="tight"
)
plt.show()