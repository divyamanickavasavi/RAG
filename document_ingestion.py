
import pymupdf
import os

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
for item in all_chunks:
    print("\nText:", item["text"])
    print("Metadata:", item["metadata"])
