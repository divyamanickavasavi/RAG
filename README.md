# RAG Project

This repository contains the tasks I completed while learning about Retrieval-Augmented Generation (RAG).

## Tasks Completed

**1. Document Ingestion and Text Chunking**
- Extracted text from PDF files using PyMuPDF.
- Extracted text page by page.
- Implemented text chunking with size and overlap.
- Stored document name, page number and chunk number.

**2. Text Embeddings and Semantic Search**
- Used the all-MiniLM-L6-v2 model.
- Generated text embeddings.
- Checked embedding dimensions (384).
- Implemented semantic search using cosine similarity.
- Retrieved the top 3 matching results.
- Tested with five different queries.

## Technologies Used
- Python
- PyMuPDF
- Sentence Transformers
- Scikit-learn
- NumPy

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the Python files:

```bash
python document_ingestion.py
python text_embeddings_semantic_search.py
```
