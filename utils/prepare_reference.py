import pandas as pd
import numpy as np


def load_and_prepare_data(input_path="data/raw/supply_chain_data.csv"):
    df = pd.read_csv(input_path)

    # -----------------------------
    # 1. Select relevant columns
    # -----------------------------
    df = df[[
        "Supplier name",
        "Location",
        "Product type",
        "Lead times",
        "Shipping costs",
        "Manufacturing costs",
        "Defect rates",
        "Routes"
    ]]

    # -----------------------------
    # 2. Rename columns
    # -----------------------------
    df.columns = [
        "supplier",
        "location",
        "product",
        "lead_time",
        "shipping_cost",
        "manufacturing_cost",
        "defect_rate",
        "route"
    ]

    # -----------------------------
    # 3. Handle missing values
    # -----------------------------
    df = df.dropna()

    # -----------------------------
    # 4. Normalize text
    # -----------------------------
    for col in ["supplier", "location", "product"]:
        df[col] = df[col].astype(str).str.lower().str.strip()

    # -----------------------------
    # 5. Convert dtypes
    # -----------------------------
    numeric_cols = ["lead_time", "shipping_cost", "manufacturing_cost", "defect_rate"]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()

    # -----------------------------
    # 6. Create combined_text (for embeddings)
    # -----------------------------
    df["combined_text"] = (
        df["supplier"] + " " +
        df["product"] + " " +
        df["location"]
    )

    # -----------------------------
    # 7. Compute dataset statistics (IMPORTANT)
    # -----------------------------
    avg_lead_time = df["lead_time"].mean()

    df["lead_time_vs_avg"] = df["lead_time"] / avg_lead_time

    # Cost percentile (VERY IMPORTANT for insights)
    df["cost_percentile"] = df["manufacturing_cost"].rank(pct=True)

    # Defect percentile (optional but strong)
    df["defect_percentile"] = df["defect_rate"].rank(pct=True)

    # -----------------------------
    # 8. Save cleaned dataset
    # -----------------------------
    output_path = "data/processed/reference_corpus.csv"
    df.to_csv(output_path, index=False)

    print(f"✅ Saved cleaned dataset to {output_path}")
    print(df.head())

    return df


if __name__ == "__main__":
    load_and_prepare_data()