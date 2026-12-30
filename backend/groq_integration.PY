
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-120b"


def generate_answer(question, retrieved_chunks):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_chunks:
        return "The document does not contain enough information to answer this question."

    context = ""

    sources = set()

    for chunk in retrieved_chunks:

        metadata = chunk["metadata"]

        context += f"\n{chunk['text']}\n"

        sources.add(
            (metadata["document_name"], metadata["page_number"])
        )

    prompt = f"""
    Answer the question using ONLY the context provided below.

    If the context does not contain enough information,
    clearly say that the document does not contain enough
    information to answer the question.

    Do not guess or use outside knowledge.

    Context:
    {context}

    Question:
    {question}

    Provide a clear and simple answer.
    """

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    
    return answer 