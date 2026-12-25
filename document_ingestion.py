
import pymupdf
import os


def extract_and_chunk_pdf(pdf_path, chunk_size=500, chunk_overlap=100):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    all_chunks = []
    document_name = os.path.basename(pdf_path)

    try:
        with pymupdf.open(pdf_path) as document:

            if not document.is_pdf:
                raise ValueError("Invalid PDF file.")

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

    except (pymupdf.FileDataError, PermissionError) as error:
        raise RuntimeError(f"Unable to read PDF: {error}") from error

    return all_chunks


if __name__ == "__main__":

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(BASE_DIR, "sample.pdf")

    all_chunks = extract_and_chunk_pdf(pdf_path)

    print("PDF extraction completed!")
    print("Total chunks:", len(all_chunks))

    if not all_chunks:
        print("No extractable text found in the PDF.")