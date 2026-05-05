import pandas as pd
import os


# -----------------------------
# Path
# -----------------------------
REFERENCE_PATH = "data/processed/reference_corpus.csv"


# -----------------------------
# Load dataset
# -----------------------------
def load_dataset():
    if not os.path.exists(REFERENCE_PATH):
        raise FileNotFoundError("❌ reference_corpus.csv not found")

    df = pd.read_csv(REFERENCE_PATH)
    return df


# -----------------------------
# Benchmark function
# -----------------------------
def benchmark_entity(entities):
    df = load_dataset()

    lead_time = entities.get("lead_time")
    manufacturing_cost = entities.get("manufacturing_cost")
    defect_rate = entities.get("defect_rate")

    insights = []

    # -----------------------------
    # LEAD TIME vs AVERAGE
    # -----------------------------
    if lead_time:
        avg_lead = df["lead_time"].mean()

        if lead_time > avg_lead * 1.3:
            insights.append("Lead time significantly above average")
        elif lead_time < avg_lead * 0.7:
            insights.append("Lead time below average (efficient)")
        else:
            insights.append("Lead time near dataset average")

    else:
        insights.append("Lead time unavailable")

    # -----------------------------
    # COST vs PERCENTILE
    # -----------------------------
    if manufacturing_cost:
        p80 = df["manufacturing_cost"].quantile(0.8)

        if manufacturing_cost > p80:
            insights.append("Manufacturing cost in top 20% (high cost)")
        else:
            insights.append("Manufacturing cost within normal range")

    else:
        insights.append("Manufacturing cost unavailable")

    # -----------------------------
    # DEFECT RATE CHECK
    # -----------------------------
    if defect_rate:
        avg_defect = df["defect_rate"].mean()

        if defect_rate > avg_defect * 1.5:
            insights.append("High defect rate compared to dataset")
        else:
            insights.append("Defect rate within acceptable range")

    else:
        insights.append("Defect rate unavailable")

    return insights


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document
    from extraction import extract_entities

    sample_path = "data/simulated_docs/doc_2.txt"

    text = ingest_document(sample_path)
    entities = extract_entities(text)

    insights = benchmark_entity(entities)

    print("\n--- Benchmark Insights ---\n")
    for i in insights:
        print("-", i)