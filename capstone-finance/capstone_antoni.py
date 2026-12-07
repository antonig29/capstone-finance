import pandas as pd

df = pd.read_csv("data/capstone_finance.csv")
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())



#DATA QUALITY ISSUES OBSERVED

#1)Profit has negative values. They mostly appear on Default loans, so they look like real losses and not errors.
#2) Column names have spaces and capitals
#3) Industry has typos and extra spaces
