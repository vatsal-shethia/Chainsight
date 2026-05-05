# -----------------------------
# Weights
# -----------------------------
WEIGHTS = {
    "geopolitical": 0.35,
    "environmental": 0.25,
    "economic": 0.25,
    "technological": 0.15
}


# -----------------------------
# Convert flags → category score
# -----------------------------
def compute_category_score(flags):
    if not flags:
        return 0

    # First flag = 40, additional = +15 (reduced impact)
    score = 40 + (len(flags) - 1) * 15

    # Cap to avoid dominance
    return min(score, 80)


# -----------------------------
# Compute final risk score
# -----------------------------
def compute_risk_score(risks):
    category_scores = {}

    for category, flags in risks.items():
        category_scores[category] = compute_category_score(flags)

    final_score = 0

    for category, weight in WEIGHTS.items():
        final_score += category_scores.get(category, 0) * weight

    final_score = round(final_score, 2)

    return final_score, category_scores


# -----------------------------
# Risk level classification
# -----------------------------
def classify_risk(score):
    if score <= 30:
        return "Low"
    elif score <= 55:
        return "Medium"
    elif score <= 75:
        return "High"
    else:
        return "Critical"


# -----------------------------
# Wrapper
# -----------------------------
def score_risk(risks):
    final_score, category_scores = compute_risk_score(risks)
    risk_level = classify_risk(final_score)

    return {
        "risk_score": final_score,
        "risk_level": risk_level,
        "category_scores": category_scores
    }


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document
    from extraction import extract_entities
    from risk_mapper import map_risks

    sample_path = "data/simulated_docs/doc_1.txt"

    text = ingest_document(sample_path)
    entities = extract_entities(text)
    risks = map_risks(entities)

    result = score_risk(risks)

    print("\n--- Risk Score ---\n")
    print(f"Score: {result['risk_score']}")
    print(f"Level: {result['risk_level']}")
    print("\nCategory Breakdown:")
    for k, v in result["category_scores"].items():
        print(f"{k}: {v}")