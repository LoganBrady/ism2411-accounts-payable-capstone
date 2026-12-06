import pandas as pd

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