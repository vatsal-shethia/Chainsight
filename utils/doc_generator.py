import pandas as pd
import random
import os
from fpdf import FPDF

# -----------------------------
# Paths
# -----------------------------
INPUT_PATH = "data/processed/reference_corpus.csv"
OUTPUT_DIR = "data/simulated_docs/"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# -----------------------------
# Noise helpers
# -----------------------------
def random_noise():
    noise_phrases = [
        "Please review urgently.",
        "As per last discussion.",
        "Confidential shipment.",
        "Subject to delay due to external factors.",
        "Internal use only.",
        "Priority order."
    ]
    return random.choice(noise_phrases)

# -----------------------------
# Safe value extractor
# -----------------------------
def safe_value(row, key, default="N/A", cast_type=None):
    value = row.get(key, default)
    
    if pd.isna(value):
        return default
    
    if cast_type:
        try:
            return cast_type(value)
        except:
            return default
    
    return value

# -----------------------------
# Create paragraph
# -----------------------------
def create_document_text(row):
    supplier = safe_value(row, 'supplier')
    location = safe_value(row, 'location')
    product = safe_value(row, 'product')
    route = safe_value(row, 'route')
    lead_time = safe_value(row, 'lead_time', 0, int)
    manufacturing_cost = safe_value(row, 'manufacturing_cost')
    shipping_cost = safe_value(row, 'shipping_cost')
    defect_rate = safe_value(row, 'defect_rate')

    templates = [
        f"""
This document outlines procurement and shipment details for a recent order processed through our supply chain network.

The supplier, {supplier}, based in {location}, is responsible for delivering {product} as part of an ongoing contract. The shipment is expected to follow the route {route}, with an estimated lead time of approximately {lead_time} days.

The manufacturing cost associated with this batch is around {manufacturing_cost}, while logistics and shipping expenses are estimated at {shipping_cost}. Current inspection reports indicate a defect rate close to {defect_rate}, which is within acceptable tolerance but should be monitored.

Additional notes: {random_noise()} Any delays or disruptions may impact downstream distribution schedules.
""",

        f"""
As part of our latest supplier engagement, we have onboarded {supplier} located in {location} for the supply of {product}.

The shipment is routed via {route}, and preliminary estimates suggest a lead time of {lead_time} days. Cost analysis indicates manufacturing expenses of {manufacturing_cost} along with shipping costs nearing {shipping_cost}.

Quality inspection results show a defect rate of {defect_rate}. While this falls within operational limits, continued monitoring is recommended to ensure consistency.

Operational remark: {random_noise()} Please ensure all compliance checks are completed before final dispatch.
""",

        f"""
This report summarizes key supply chain parameters for materials sourced from {supplier} in {location}.

The product category includes {product}, with shipments expected along the route {route}. Based on current estimates, lead time is projected at {lead_time} days.

Cost structures indicate manufacturing costs at {manufacturing_cost} and shipping expenditures of {shipping_cost}. Observed defect rates stand at approximately {defect_rate}, which may require periodic review depending on batch variation.

Internal note: {random_noise()} Supply continuity depends on stable logistics and supplier adherence to timelines.
"""
    ]

    return random.choice(templates).strip()

# -----------------------------
# Save TXT
# -----------------------------
def save_txt(content, filename):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

# -----------------------------
# Save PDF
# -----------------------------
def save_pdf(content, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)

    # Multi-line wrapped text
    pdf.multi_cell(0, 8, content)

    pdf.output(filename)

# -----------------------------
# Main generator
# -----------------------------
def generate_docs():
    # Check input file
    if not os.path.exists(INPUT_PATH):
        raise FileNotFoundError(f"❌ Input file not found: {INPUT_PATH}")

    df = pd.read_csv(INPUT_PATH)

    if df.empty:
        raise ValueError("❌ Input CSV is empty.")

    if len(df) < 4:
        raise ValueError("❌ Need at least 4 rows in dataset.")

    # Random sampling (change/remove random_state for full randomness)
    sampled = df.sample(4, random_state=42).reset_index(drop=True)

    for i, row in sampled.iterrows():
        content = create_document_text(row)

        if i < 2:
            filepath = os.path.join(OUTPUT_DIR, f"doc_{i+1}.txt")
            save_txt(content, filepath)
        else:
            filepath = os.path.join(OUTPUT_DIR, f"doc_{i+1}.pdf")
            save_pdf(content, filepath)

        print(f"✅ Created: {filepath}")

# -----------------------------
# Entry point
# -----------------------------
if __name__ == "__main__":
    generate_docs()