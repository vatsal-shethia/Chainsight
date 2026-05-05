import os
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# -----------------------------
# Prompt builder
# -----------------------------
def build_prompt(entities, risk_output, benchmark_insights):
    supplier = entities.get("supplier", "Unknown Supplier")
    location = entities.get("location", "Unknown Location")
    product = entities.get("product", "Unknown Product")
    lead_time = entities.get("lead_time", "Unknown")

    risk_score = risk_output.get("risk_score")
    risk_level = risk_output.get("risk_level")

    insights_text = "\n".join(f"- {i}" for i in benchmark_insights)

    prompt = f"""
You are a supply chain risk analyst at a global insurance advisory firm.

Supplier Details:
- Supplier: {supplier}
- Location: {location}
- Product: {product}
- Lead Time: {lead_time} days

Risk Assessment:
- Score: {risk_score}/100
- Level: {risk_level}

Benchmark Insights:
{insights_text}

Write a 3-4 sentence professional risk advisory note.

Focus on:
1. Primary risk driver
2. Business impact
3. Recommendation

Do not exceed 4 sentences.
Avoid generic statements.
"""

    return prompt.strip()


# -----------------------------
# Generate advisory
# -----------------------------
def generate_advisory(entities, risk_output, benchmark_insights):
    prompt = build_prompt(entities, risk_output, benchmark_insights)

    response = client.models.generate_content(
        model="gemini-2.0-flash",   # ✅ correct + supported
        contents=prompt
    )

    return response.text.strip()


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document
    from extraction import extract_entities
    from risk_mapper import map_risks
    from scorer import score_risk
    from benchmarker import benchmark_entity

    sample_path = "data/simulated_docs/doc_2.txt"

    text = ingest_document(sample_path)
    entities = extract_entities(text)
    risks = map_risks(entities)
    score = score_risk(risks)
    insights = benchmark_entity(entities)

    advisory = generate_advisory(entities, score, insights)

    print("\n--- Gemini Advisory ---\n")
    print(advisory)