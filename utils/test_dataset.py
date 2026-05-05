import pandas as pd

df = pd.read_csv("data/raw/supply_chain_data.csv")

print("Columns:")
print(df.columns)

print("\nSample:")
print(df.head())