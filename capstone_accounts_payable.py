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
# - Days To Pay has a maximum of 9,999, far above the median of 29;
#   I need to investigate it before deciding how to handle it.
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

# Initial inspection notes: 
# Invoice Date, Department, and Days To Pay have missing values.
# Amount is text, with dollar signs and commas.
# Expense Category has inconsistent capitalization and spacing, plus misspellings such as office suplies and Sofware.
# There are 40 exact duplicate rows.
# Days To Pay reaches 9,999, far above the median of 29; flag it to investigate before deciding how to handle it.
# The column names have spaces and capitals.