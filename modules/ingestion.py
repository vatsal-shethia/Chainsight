import pdfplumber
import fitz  # PyMuPDF
import os


# -----------------------------
# TXT Reader
# -----------------------------
def read_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


# -----------------------------
# PDF Extraction (Primary: pdfplumber)
# -----------------------------
def extract_with_pdfplumber(file_path):
    text = ""

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""

    except Exception as e:
        print(f"⚠️ pdfplumber failed: {e}")
        return None

    return text


# -----------------------------
# PDF Extraction (Fallback: PyMuPDF)
# -----------------------------
def extract_with_pymupdf(file_path):
    text = ""

    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()

    except Exception as e:
        print(f"⚠️ PyMuPDF failed: {e}")
        return None

    return text


# -----------------------------
# Clean Text
# -----------------------------
def clean_text(text):
    if not text:
        return ""

    # Basic cleanup
    text = text.replace("\n", " ")
    text = text.replace("\t", " ")

    # Remove extra spaces
    text = " ".join(text.split())

    return text.strip()


# -----------------------------
# Main ingestion function
# -----------------------------
def ingest_document(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"❌ File not found: {file_path}")

    ext = file_path.lower().split(".")[-1]

    # -----------------------------
    # TXT
    # -----------------------------
    if ext == "txt":
        raw_text = read_txt(file_path)

    # -----------------------------
    # PDF
    # -----------------------------
    elif ext == "pdf":
        raw_text = extract_with_pdfplumber(file_path)

        if not raw_text:
            print("🔁 Falling back to PyMuPDF...")
            raw_text = extract_with_pymupdf(file_path)

    else:
        raise ValueError("❌ Unsupported file type. Only PDF and TXT allowed.")

    cleaned = clean_text(raw_text)

    if not cleaned:
        raise ValueError("❌ No readable text extracted.")

    return cleaned


# -----------------------------
# Test run
# -----------------------------
if __name__ == "__main__":
    sample_path = "data/simulated_docs/doc_2.txt"  # change if needed
    text = ingest_document(sample_path)

    print("\n--- Extracted Text ---\n")
    print(text[:500])  # preview