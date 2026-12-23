import argparse
from functools import lru_cache

import chromadb
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import env_loader

PDF_PATH = "src/minion/agents/rag_agent/data/company_policies.pdf"
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "company_policies"


def get_document():

    print(f"document found: {PDF_PATH}")
    loader = PyPDFLoader(str(PDF_PATH))
    return loader.load()


def get_chunks():
    document = get_document()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=300)
    chunks = splitter.split_documents(documents=document)
    return chunks


@lru_cache(maxsize=1)
def get_embedding_model():
    return HuggingFaceEmbeddings(model_name=env_loader.embedding_model_name)


def get_existing_count() -> int:
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    try:
        return client.get_collection(COLLECTION_NAME).count()
    except chromadb.errors.NotFoundError:
        return 0


def get_vector_store(force: bool = False):
    existing_count = get_existing_count()

    if existing_count > 0 and not force:
        print(
            f"Vector store already has {existing_count} chunks in ChromaDB; "
            "skipping ingestion."
        )
        print("Run with --force to delete and rebuild the collection.")
        return None

    if force and existing_count > 0:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        client.delete_collection(COLLECTION_NAME)
        print("Deleted existing collection.")

    chunks = get_chunks()
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
    )
    print(f"Stored {len(chunks)} chunks in ChromaDB")
    return vector_store


def main():
    parser = argparse.ArgumentParser(description="Ingest company policies into ChromaDB.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Delete the existing collection and re-ingest all policy chunks.",
    )
    args = parser.parse_args()
    get_vector_store(force=args.force)


if __name__ == "__main__":
    main()
