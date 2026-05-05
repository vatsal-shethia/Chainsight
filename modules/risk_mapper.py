import pandas as pd
import os


# -----------------------------
# Paths
# -----------------------------
COUNTRY_PATH = "data/processed/country_risk_table.csv"
PRODUCT_PATH = "data/processed/product_risk_table.csv"
REFERENCE_PATH = "data/processed/reference_corpus.csv"


# -----------------------------
# City → Country Mapping
# -----------------------------
CITY_TO_COUNTRY = {
    "delhi": "india",
    "bangalore": "india",
    "mumbai": "india",
    "chennai": "india"
}


# -----------------------------
# Load lookup tables
# -----------------------------
def load_tables():
    if not os.path.exists(COUNTRY_PATH):
        raise FileNotFoundError("❌ country_risk_table.csv not found")

    if not os.path.exists(PRODUCT_PATH):
        raise FileNotFoundError("❌ product_risk_table.csv not found")

    country_df = pd.read_csv(COUNTRY_PATH)
    product_df = pd.read_csv(PRODUCT_PATH)

    return country_df, product_df


# -----------------------------
# Normalize helpers
# -----------------------------
def normalize(text):
    if not text:
        return None
    return str(text).lower().strip()


# -----------------------------
# Country lookup
# -----------------------------
def get_country_risk(location, country_df):
    location = normalize(location)

    if not location:
        return None

    # Map city → country
    for city, country in CITY_TO_COUNTRY.items():
        if city in location:
            location = country
            break

    for _, row in country_df.iterrows():
        if row["country_name"] in location:
            return row

    return None


# -----------------------------
# Product lookup
# -----------------------------
def get_product_risk(product, product_df):
    product = normalize(product)

    if not product:
        return None

    for _, row in product_df.iterrows():
        if row["product_category"] in product:
            return row

    return None


# -----------------------------
# Contextual Risk (DATASET-BASED)
# -----------------------------
def add_contextual_risk(entities, risks):
    if not os.path.exists(REFERENCE_PATH):
        return

    df = pd.read_csv(REFERENCE_PATH)

    lead_time = entities.get("lead_time")

    if lead_time:
        avg_lead = df["lead_time"].mean()

        if lead_time > avg_lead * 1.3:
            risks["economic"].append("Lead time significantly above dataset average")
        elif lead_time < avg_lead * 0.7:
            risks["economic"].append("Lead time below average (efficient supply)")


# -----------------------------
# Main risk mapping
# -----------------------------
def map_risks(entities):
    country_df, product_df = load_tables()

    location = entities.get("location")
    product = entities.get("product")
    lead_time = entities.get("lead_time")

    risks = {
        "geopolitical": [],
        "environmental": [],
        "economic": [],
        "technological": []
    }

    # -----------------------------
    # COUNTRY RISKS
    # -----------------------------
    country_row = get_country_risk(location, country_df)

    if country_row is not None:
        if country_row["geo_risk"] in ["high", "medium"]:
            risks["geopolitical"].append(
                f"{country_row['geo_risk'].capitalize()} geopolitical risk in {country_row['country_name']}"
            )

        if country_row["env_risk"] in ["high", "medium"]:
            risks["environmental"].append(
                f"{country_row['env_risk'].capitalize()} environmental risk in {country_row['country_name']}"
            )

        if country_row["eco_risk"] in ["high", "medium"]:
            risks["economic"].append(
                f"{country_row['eco_risk'].capitalize()} economic risk in {country_row['country_name']}"
            )

    else:
        risks["geopolitical"].append("Unknown country risk")

    # -----------------------------
    # PRODUCT RISKS
    # -----------------------------
    product_row = get_product_risk(product, product_df)

    if product_row is not None:
        if product_row["tech_risk"] in ["high", "medium"]:
            risks["technological"].append(
                f"{product_row['tech_risk'].capitalize()} tech dependency: {product}"
            )

        if product_row["eco_risk"] in ["high", "medium"]:
            risks["economic"].append(
                f"{product_row['eco_risk'].capitalize()} market volatility: {product}"
            )

    else:
        risks["technological"].append("Unknown product risk")

    # -----------------------------
    # LEAD TIME RISKS
    # -----------------------------
    if lead_time:
        if lead_time > 50:
            risks["economic"].append("High supply delay risk (>50 days)")
        elif lead_time > 25:
            risks["economic"].append("Moderate supply delay risk (>25 days)")
        else:
            risks["economic"].append("Low lead time risk")

    else:
        risks["economic"].append("Lead time unknown")

    # -----------------------------
    # CONTEXTUAL DATASET RISKS
    # -----------------------------
    add_contextual_risk(entities, risks)

    return risks


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document
    from extraction import extract_entities

    sample_path = "data/simulated_docs/doc_2.txt"

    text = ingest_document(sample_path)
    entities = extract_entities(text)

    risks = map_risks(entities)

    print("\n--- Risk Flags ---\n")
    for k, v in risks.items():
        print(f"{k}: {v}")