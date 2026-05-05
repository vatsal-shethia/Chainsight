# Chainsight

## Description

Chainsight is a comprehensive supply chain risk analysis tool built with Streamlit, designed to process supply chain documents and provide intelligent risk assessments. Inspired by Marsh McLennan Sentrisk, this application extracts key entities from uploaded documents, maps them to risk factors, computes risk scores, and generates actionable insights using advanced NLP and machine learning techniques.

The tool analyzes documents to identify suppliers, locations, products, routes, lead times, and contract values, then evaluates geopolitical, environmental, economic, and technological risks. It provides benchmark comparisons, similarity-based supplier recommendations, and AI-generated advisory notes to help businesses mitigate supply chain vulnerabilities.

## Features

- **Document Ingestion**: Supports PDF and TXT file uploads with robust text extraction using pdfplumber and PyMuPDF
- **Entity Extraction**: Rule-based and spaCy-powered extraction of supply chain entities (suppliers, locations, products, routes, lead times, contract values)
- **Risk Mapping**: Automated risk assessment using pre-built lookup tables for countries and products
- **Risk Scoring**: Weighted scoring algorithm across multiple risk categories with configurable thresholds
- **Benchmarking**: Comparative analysis against industry standards and historical data
- **AI-Powered Insights**: LLM-generated professional advisory notes using Google's Gemini API
- **Similarity Search**: Semantic search for similar suppliers using sentence transformers and cosine similarity
- **Interactive UI**: Modern, corporate-styled Streamlit interface with real-time processing
- **Export Functionality**: JSON export of complete analysis reports

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/vatsal-shethia/Chainsight.git
   cd Chainsight
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   # or
   source venv/bin/activate     # On macOS/Linux
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   Create a `.env` file in the root directory and add your Gemini API key:

   ```
   GEMINI_API_KEY=your_api_key_here
   ```

5. Ensure data files are in place:
   The application requires pre-processed data files in the `data/` directory:
   - `data/processed/country_risk_table.csv`
   - `data/processed/product_risk_table.csv`
   - `data/processed/reference_corpus.csv`
   - `data/embeddings/corpus_embeddings.npy`

## Usage

1. Start the application:

   ```bash
   streamlit run app.py
   ```

2. Open your browser to the provided URL (typically http://localhost:8501)

3. Upload a supply chain document (PDF or TXT format)

4. View the extracted entities, risk analysis, and insights in the interactive dashboard

5. Download the full analysis report as JSON

## Project Structure

```
Chainsight/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables (API keys)
├── modules/                       # Core application modules
│   ├── ingestion.py               # Document text extraction
│   ├── extraction.py              # Entity extraction from text
│   ├── risk_mapper.py             # Risk mapping using lookup tables
│   ├── scorer.py                  # Risk scoring algorithm
│   ├── benchmarker.py             # Benchmarking against standards
│   ├── llm_insights.py            # AI-powered advisory generation
│   └── similarity.py              # Semantic similarity search
├── utils/                         # Utility scripts
│   ├── data_cleaning.py           # Data preprocessing utilities
│   ├── doc_generator.py           # Document generation tools
│   ├── embed_corpus.py            # Embedding generation
│   └── prepare_reference.py       # Reference data preparation
├── data/                          # Data files and embeddings
│   ├── raw/                       # Raw input data
│   │   └── supply_chain_data.csv
│   ├── processed/                 # Cleaned and processed data
│   │   ├── cleaned_data.csv
│   │   ├── country_risk_table.csv
│   │   ├── product_risk_table.csv
│   │   └── reference_corpus.csv
│   ├── embeddings/                # Pre-computed embeddings
│   │   └── corpus_embeddings.npy
│   └── simulated_docs/            # Sample documents for testing
│       ├── doc_1.txt
│       └── doc_2.txt
└── assets/                        # Static assets (if any)
```

## Dependencies

Key dependencies include:

- **Streamlit**: Web application framework
- **spaCy**: Natural language processing
- **sentence-transformers**: Text embeddings for similarity
- **pandas**: Data manipulation
- **scikit-learn**: Machine learning utilities
- **pdfplumber/PyMuPDF**: PDF text extraction
- **Google Generative AI**: LLM for insights
- **NumPy**: Numerical computations

See `requirements.txt` for the complete list of dependencies with versions.

## Configuration

The application uses several configuration options:

- **Risk Weights**: Configurable weights for different risk categories in `scorer.py`
- **Similarity Model**: Uses `all-MiniLM-L6-v2` sentence transformer (configurable in `similarity.py`)
- **LLM Model**: Uses Google's Gemini API (requires API key)
- **Lookup Tables**: CSV-based risk tables for countries and products

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is proprietary software developed for Marsh McLennan. All rights reserved.

## Acknowledgments

- Inspired by Marsh McLennan Sentrisk platform
- Built for IMEA OPEX Analytics · Knowledge Services
