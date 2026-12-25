import argparse
import hashlib
from pathlib import Path
from functools import lru_cache

import chromadb
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import env_loader

DATA_DIR = Path("src/minion/agents/rag_agent/data")
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "company_policies"


@lru_cache(maxsize=1)
def get_embedding_model():
    return HuggingFaceEmbeddings(model_name=env_loader.embedding_model_name)


def get_vector_store():
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
        embedding_function=get_embedding_model(),
    )


def get_pdf_files():
    return list(DATA_DIR.glob("*.pdf"))


def get_chunks(pdf_path: Path):
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=300,
    )

    chunks = splitter.split_documents(documents)

    for chunk in chunks:
        chunk.metadata["source"] = pdf_path.name

    return chunks


def generate_chunk_ids(chunks):
    ids = []

    for chunk in chunks:
        content = (
            f"{chunk.metadata['source']}:"
            f"{chunk.metadata.get('page', 0)}:"
            f"{chunk.page_content}"
        )

        chunk_id = hashlib.sha256(content.encode("utf-8")).hexdigest()

        ids.append(chunk_id)

    return ids


def get_existing_ids(vector_store):
    existing_ids = set()
    offset = 0
    batch_size = 1000

    while True:
        result = vector_store.get(
            limit=batch_size,
            offset=offset,
            include=[],
        )

        ids = result["ids"]
        existing_ids.update(ids)

        if len(ids) < batch_size:
            break

        offset += batch_size

    return existing_ids


def ingest_all_pdfs(force: bool = False):
    pdf_files = get_pdf_files()

    if not pdf_files:
        print("No PDF files found.")
        return

    vector_store = get_vector_store()

    if force:
        client = chromadb.PersistentClient(path=CHROMA_DIR)

        try:
            client.delete_collection(COLLECTION_NAME)
            print("Existing collection deleted.")
        except Exception:
            pass

        vector_store = get_vector_store()

    existing_ids = get_existing_ids(vector_store)

    total_added = 0

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")

        chunks = get_chunks(pdf_path)

        if not chunks:
            print(f"No chunks generated for {pdf_path.name}")
            continue

        chunk_ids = generate_chunk_ids(chunks)

        new_documents = []
        new_ids = []

        for chunk, chunk_id in zip(chunks, chunk_ids):
            if chunk_id not in existing_ids:
                new_documents.append(chunk)
                new_ids.append(chunk_id)

        if not new_documents:
            print(f"Already ingested: {pdf_path.name}")
            continue

        vector_store.add_documents(
            documents=new_documents,
            ids=new_ids,
        )

        existing_ids.update(new_ids)
        total_added += len(new_documents)

        print(f"Added {len(new_documents)} chunks from {pdf_path.name}")

    print(f"Ingestion completed. Total new chunks: {total_added}")


def main():
    parser = argparse.ArgumentParser(description="Ingest company PDFs into ChromaDB.")

    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete and rebuild the entire ChromaDB collection.",
    )

    args = parser.parse_args()

    ingest_all_pdfs(force=args.force)


if __name__ == "__main__":
    main()
