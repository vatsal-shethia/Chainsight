import pandas as pd

def load_and_clean_data(path="data/raw/supply_chain_data.csv"):
    df = pd.read_csv(path)

    # Select relevant columns
    df = df[[
        "Supplier name",
        "Location",
        "Product type",
        "Lead times",
        "Shipping times",
        "Shipping costs",
        "Manufacturing costs",
        "Defect rates",
        "Routes"
    ]]

    # Rename columns (clean naming)
    df.columns = [
        "supplier",
        "location",
        "product",
        "lead_time",
        "shipping_time",
        "shipping_cost",
        "manufacturing_cost",
        "defect_rate",
        "route"
    ]

    # Basic cleaning
    df = df.dropna()
    df["supplier"] = df["supplier"].str.lower()
    df["product"] = df["product"].str.lower()
    df["location"] = df["location"].str.lower()

    df["combined_text"] = (
        df["supplier"] + " " +
        df["product"] + " " +
        df["location"]
    )

    return df


if __name__ == "__main__":
    df = load_and_clean_data()
    print(df.head())

df.to_csv("data/processed/cleaned_data.csv", index=False)