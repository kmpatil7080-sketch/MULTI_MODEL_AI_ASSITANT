
from io import BytesIO
import uuid

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# Load the embedding model only when needed
_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    return _embedding_model


def extract_pdf_text(pdf_bytes):
    """Extract text from an uploaded PDF."""

    reader = PdfReader(BytesIO(pdf_bytes))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append(
                f"[Page {page_number}]\n{text}"
            )

    full_text = "\n\n".join(pages)

    if not full_text.strip():
        raise ValueError(
            "No readable text found. The PDF may be scanned or image-based."
        )

    return full_text


def split_text(text, chunk_size=1000, overlap=150):
    """Split document text into overlapping chunks."""

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def process_pdf(pdf_bytes):
    """Extract, split, embed, and store PDF content."""

    text = extract_pdf_text(pdf_bytes)
    chunks = split_text(text)

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True
    ).tolist()

    # Create an in-memory ChromaDB collection
    client = chromadb.EphemeralClient()

    collection = client.create_collection(
        name=f"pdf_{uuid.uuid4().hex}"
    )

    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=chunks,
        embeddings=embeddings
    )

    return collection, len(chunks)


def ask_pdf(collection, question, results_count=4):
    """Find relevant PDF sections for a question."""

    model = get_embedding_model()

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=min(results_count, collection.count())
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "I could not find relevant information in this PDF."

    return "\n\n".join(documents)
