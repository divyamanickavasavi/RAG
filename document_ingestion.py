
import pymupdf
import os

from sentence_transformers import SentenceTransformer
pdf_path = "sample.pdf"
chunk_size = 500
chunk_overlap = 100
if chunk_size <= 0:
    raise ValueError("Chunk size must be greater than zero.")
if chunk_overlap < 0:
    raise ValueError("Chunk overlap cannot be negative.")
if chunk_overlap >= chunk_size:
    raise ValueError("Chunk overlap must be smaller than chunk size.")
try:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError("PDF file not found.")
    document = pymupdf.open(pdf_path)
    if not document.is_pdf:
        raise ValueError("Invalid PDF file.")
except FileNotFoundError as e:
    print("Error:", e)
    exit()
except (ValueError, pymupdf.FileDataError) as e:
    print("Error: Invalid or corrupted PDF file.", e)
    exit()
except PermissionError:
    print("Error: Permission denied. Cannot read the PDF file.")
    exit()
except Exception as e:
    print("Error: Unable to open PDF file.", e)
    exit()
all_chunks = []
document_name = os.path.basename(pdf_path)
for page_number, page in enumerate(document, start=1):
    try:
        text = page.get_text("text")
    except Exception as e:
        print(f"Error reading page {page_number}: {e}")
        continue
    text = "\n".join(
        line.strip() for line in text.splitlines()
    )
    if not text.strip():
        continue
    start = 0
    chunk_number = 1
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            all_chunks.append({
                "text": chunk,
                "metadata": {
                    "document_name": document_name,
                    "page_number": page_number,
                    "chunk_number": chunk_number
                }
            })
            chunk_number += 1
        if end == len(text):
            break
        start = end - chunk_overlap
document.close()
print("Total chunks:", len(all_chunks))
print("\nLoading embedding model...")
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)
print("Embedding model loaded successfully!")
if not all_chunks:
    print("No text chunks available for embedding.")
    exit()
texts = [chunk["text"] for chunk in all_chunks]
embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    show_progress_bar=True
)
print("\nEmbeddings generated successfully!")
print("Embedding shape:", embeddings.shape)
query = "What is the main topic of this document?"
query_embedding = model.encode(
    query,
    convert_to_numpy=True
)
print("\nQuery:", query)
print("Query embedding shape:", query_embedding.shape)
embedded_chunks = []
for i, chunk in enumerate(all_chunks):
    embedded_chunks.append({
        "text": chunk["text"],
        "embedding": embeddings[i],
        "metadata": chunk["metadata"]
    })
print("\nTotal embedded chunks:", len(embedded_chunks))
print("\nSample embedded chunk:")
print("Text:", embedded_chunks[0]["text"])
print("Metadata:", embedded_chunks[0]["metadata"])
print("Embedding dimensions:",
      embedded_chunks[0]["embedding"].shape)
print("\nText embedding implementation completed!")