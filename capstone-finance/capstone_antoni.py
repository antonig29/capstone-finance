import pandas as pd

df = pd.read_csv("data/capstone_finance.csv")
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())



#DATA QUALITY ISSUES OBSERVED

#1)Profit has negative values, so they look like real losses and not errors.
#2) Column names have spaces and capitals
#3) Industry has typos and extra spaces
#4)Application Date: 30 blanks, mixed formats
#5)Region has 128 blanks, Credit Score has 91 blanks 
#6)duplicate rows






# =====================  CLEANING  =====================

# Column names: lowercase with underscores so they're easy to type
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")


# Duplicates: exact duplicate rows would double-count loans
df = df.drop_duplicates()
print("After removing duplicates:", len(df))


# Money stored as text like $56,500.00 or -$84,596.43.
# take away $ and , so it converts to a number negatives stay negative.
for col in ["loan_amount", "profit"]:
    df[col] = pd.to_numeric(
        df[col].str.replace("$", "", regex=False).str.replace(",", "", regex=False),
        errors="coerce",
    )


# Negative profit is not an error it's a loss 


# Dates: mixed formats and impossible dates
df["application_date"] = pd.to_datetime(
    df["application_date"], errors="coerce", format="mixed"
)
print("Unparseable dates:", df["application_date"].isna().sum())


# Industry typos
df["industry"] = df["industry"].str.strip().str.title()
print(df["industry"].value_counts())   # spot the misspellings
df["industry"] = df["industry"].replace(
    {"Resturants": "Restaurants", "Constrction": "Construction"}
)


# Blanks
df["region"] = df["region"].fillna("Unknown")


# Credit score is a number. Median is robust to outliers and only 91 rows are blank
df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())


# Impossible values 9999 employees is a placeholder not a real amount
df = df[df["employees"] != 9999]

print("Rows at end:", len(df))
print(df.isnull().sum())

df.to_csv("data/clean_finance.csv", index=False)


