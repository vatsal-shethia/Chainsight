import spacy
import re

# Load spaCy (still used, but not relied on heavily)
nlp = spacy.load("en_core_web_sm")


# -----------------------------
# Regex patterns (IMPORTANT)
# -----------------------------
# LEAD_TIME_PATTERN = r"lead time (?:of|is|:|projected at|estimated at)?\s*(\d+)\s*days"
ROUTE_PATTERN = r"route(?:d)?(?: via| along)?\s*(Route\s*[A-Z])"
LEAD_TIME_PATTERN = r"(?:lead time.*?)(\d+)\s*days"


# -----------------------------
# Supplier extraction (RULE-BASED)
# -----------------------------
def extract_supplier(text):
    match = re.search(r"supplier\s+(\d+)", text, re.IGNORECASE)
    if match:
        return f"supplier {match.group(1)}"
    return None


# -----------------------------
# Location extraction (RULE-BASED)
# -----------------------------
def extract_location(text):
    match = re.search(r"in\s+([a-zA-Z\s]+?)(?:\.|\n|,)", text)
    if match:
        return match.group(1).strip().lower()
    return None


# -----------------------------
# Lead time extraction
# -----------------------------
def extract_lead_time(text):
    match = re.search(LEAD_TIME_PATTERN, text, re.IGNORECASE)
    return int(match.group(1)) if match else None


# -----------------------------
# Route extraction
# -----------------------------
def extract_route(text):
    match = re.search(ROUTE_PATTERN, text, re.IGNORECASE)
    return match.group(1).strip() if match else None


# -----------------------------
# Product extraction (RULE-BASED)
# -----------------------------
KNOWN_PRODUCTS = [
    "makeup", "lipstick", "skincare", "electronics",
    "semiconductors", "cosmetics", "pharmaceuticals",
    "haircare"
]


def extract_product(text):
    text_lower = text.lower()

    for product in KNOWN_PRODUCTS:
        if product in text_lower:
            return product

    return None


# -----------------------------
# Main extraction function
# -----------------------------
def extract_entities(text):
    # spaCy still runs (optional context, future extensibility)
    doc = nlp(text)

    supplier = extract_supplier(text)
    location = extract_location(text)
    product = extract_product(text)
    route = extract_route(text)
    lead_time = extract_lead_time(text)

    # -----------------------------
    # Normalization (IMPORTANT)
    # -----------------------------
    if supplier:
        supplier = supplier.strip()

    if location:
        location = location.strip().lower()

    if product:
        product = product.strip().lower()

    return {
        "supplier": supplier,
        "location": location,
        "product": product,
        "route": route,
        "lead_time": lead_time,
        "value": None  # intentionally skipped (noisy in this dataset)
    }


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document

    sample_path = "data/simulated_docs/doc_2.txt"  # change if needed
    text = ingest_document(sample_path)

    result = extract_entities(text)

    print("\n--- Extracted Entities ---\n")
    for k, v in result.items():
        print(f"{k}: {v}")