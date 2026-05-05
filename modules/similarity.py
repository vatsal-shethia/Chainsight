import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import os


# -----------------------------
# Paths
# -----------------------------
DATA_PATH = "data/processed/reference_corpus.csv"
EMBEDDINGS_PATH = "data/embeddings/corpus_embeddings.npy"


# -----------------------------
# Load model (same as before)
# -----------------------------
model = SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# Load corpus + embeddings
# -----------------------------
def load_corpus():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError("❌ reference_corpus.csv not found")

    if not os.path.exists(EMBEDDINGS_PATH):
        raise FileNotFoundError("❌ corpus_embeddings.npy not found")

    df = pd.read_csv(DATA_PATH)
    embeddings = np.load(EMBEDDINGS_PATH)

    return df, embeddings


# -----------------------------
# Create query text (IMPORTANT)
# -----------------------------
def build_query_text(extracted_data):
    supplier = extracted_data.get("supplier", "") or ""
    product = extracted_data.get("product", "") or ""
    location = extracted_data.get("location", "") or ""

    query_text = f"{supplier} {product} {location}".strip().lower()
    return query_text


# -----------------------------
# Find similar suppliers
# -----------------------------
def find_similar_suppliers(extracted_data, top_k=3):
    df, corpus_embeddings = load_corpus()

    query_text = build_query_text(extracted_data)

    if not query_text:
        raise ValueError("❌ Query text is empty")

    # Embed query
    query_embedding = model.encode([query_text])

    # Compute similarity
    scores = cosine_similarity(query_embedding, corpus_embeddings)[0]

    # Get top indices
    top_indices = scores.argsort()[-top_k:][::-1]

    results = []

    for idx in top_indices:
        row = df.iloc[idx]

        results.append({
            "supplier": row["supplier"],
            "product": row["product"],
            "location": row["location"],
            "similarity_score": round(float(scores[idx]), 4)
        })

    return results


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    from ingestion import ingest_document
    from extraction import extract_entities

    sample_path = "data/simulated_docs/doc_1.txt"

    text = ingest_document(sample_path)
    extracted = extract_entities(text)

    results = find_similar_suppliers(extracted)

    print("\n--- Top Similar Suppliers ---\n")
    for r in results:
        print(r)