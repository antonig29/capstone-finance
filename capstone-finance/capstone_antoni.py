import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)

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



# =====================  ANALYSIS  =====================

# ----- Q1: Which regions generate the most total profit? -----
q1 = df.groupby("region")["profit"].sum().sort_values(ascending=False)
print("Q1: Total profit by region ($)")
print(q1.round(0))

plt.figure(figsize=(9, 5))
q1.plot(kind="bar")
plt.title("Total Profit by Region")
plt.ylabel("Total profit ($)")
plt.axhline(0, color="black", linewidth=0.8)   # makes losses easy to see
plt.savefig("charts/q1_profit_by_region.png", bbox_inches="tight")
plt.close()



# ----- Q2: Which loan terms are the most profitable? -----
q2 = df.groupby("term_months")["profit"].sum()
print("Q2: Total profit by loan term ($)")
print(q2.round(0))

plt.figure(figsize=(9, 5))
q2.plot(kind="bar")
plt.title("Total Profit by Loan Term")
plt.xlabel("Loan term (months)")
plt.ylabel("Total profit ($)")
plt.axhline(0, color="black", linewidth=0.8)
plt.savefig("charts/q2_profit_by_term.png", bbox_inches="tight")
plt.close()



# ----- Q3: Which industries have the highest loan default rate? -----
# A loan counts as a default if its status is default
df["is_default"] = df["loan_status"] == "Default"
q3 = df.groupby("industry")["is_default"].mean().mul(100).sort_values(ascending=False)
print("Q3: Default rate by industry (%)")
print(q3.round(1))

plt.figure(figsize=(9, 5))
q3.plot(kind="bar")
plt.title("Default Rate by Industry")
plt.ylabel("Default rate (%)")
plt.savefig("charts/q3_default_by_industry.png", bbox_inches="tight")
plt.close()