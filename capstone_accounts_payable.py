import pandas as pd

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
