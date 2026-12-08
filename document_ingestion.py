import pymupdf
import os

pdf_path = "sample.pdf"
chunk_size=500
chunk_overlap=100
document=pymupdf.open(pdf_path)
all_chunks=[]
document_name=os.path.basename(pdf_path)
for page_number,page in enumerate(document,start=1):
    text=page.get_text("text")
    text=" ".join(text.split())
    if not text:
        continue
    start=0
    chunk_number=1
    while start<len(text):
        end=min(start+chunk_size,len(text))
        chunk=text[start:end].strip()
        if chunk:
            all_chunks.append({
                "text":chunk,
                "metadata":{
                    "document_name":document_name,
                    "page_number":page_number,
                    "chunk_number":chunk_number
                }
            })
            chunk_number+=1
        if end==len(text):
            break
        start=end-chunk_overlap
document.close()
print("Total chunks:",len(all_chunks))
for item in all_chunks:
    print("\nText:",item["text"])
    print("Metadata:",item["metadata"])