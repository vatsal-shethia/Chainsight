import pandas as pd
import numpy as np
import os
from sentence_transformers import SentenceTransformer


INPUT_PATH = "data/processed/reference_corpus.csv"
OUTPUT_PATH = "data/embeddings/corpus_embeddings.npy"


# -----------------------------
# Load model (IMPORTANT)
# -----------------------------
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------
# Generate embeddings
# -----------------------------
def generate_embeddings():
    if not os.path.exists(INPUT_PATH):
        raise FileNotFoundError(f"❌ File not found: {INPUT_PATH}")

    df = pd.read_csv(INPUT_PATH)

    if "combined_text" not in df.columns:
        raise ValueError("❌ 'combined_text' column missing")

    texts = df["combined_text"].fillna("").tolist()

    print(f"🔄 Encoding {len(texts)} records...")

    model = load_model()

    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    # Save embeddings
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    np.save(OUTPUT_PATH, embeddings)

    print(f"✅ Saved embeddings to {OUTPUT_PATH}")
    print(f"Shape: {embeddings.shape}")

    return embeddings


# -----------------------------
# Entry point
# -----------------------------
if __name__ == "__main__":
    generate_embeddings()
    