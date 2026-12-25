# RAG Project

This project implements the basic steps of a Retrieval-Augmented Generation (RAG) system.

## Tasks Completed

### 1. Document Ingestion and Text Chunking
- Extracted text from PDF files using PyMuPDF.
- Implemented page-wise text extraction.
- Split text into chunks using chunk size 500 and overlap 100.
- Stored document name, page number, and chunk number as metadata.

### 2. Text Embeddings and Semantic Search
- Used the `all-MiniLM-L6-v2` model to generate text embeddings.
- Generated 384-dimensional vectors.
- Implemented semantic search using cosine similarity.
- Retrieved the top 3 relevant chunks for a query.

### 3. ChromaDB Integration
- Created a persistent ChromaDB collection.
- Stored text chunks, embeddings, and metadata.
- Implemented similarity search using ChromaDB.
- Tested retrieval using 5 questions.
- Verified that stored data remains available after restarting.

## Technologies Used
- Python
- PyMuPDF
- Sentence Transformers
- Scikit-learn
- ChromaDB

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the document ingestion and embedding tasks:

```bash
python embeddings.py
```

Run ChromaDB integration:

```bash
python chroma_db.py
```

## Project Structure

```text
RAG/
├── document_ingestion.py
├── embeddings.py
├── chroma_db.py
├── sample.pdf
├── requirements.txt
└── README.md
```
