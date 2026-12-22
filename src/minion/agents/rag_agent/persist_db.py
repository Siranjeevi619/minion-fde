from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import env_loader

PDF_PATH = "src/minion/agents/rag_agent/data/company_policies.pdf"


def get_document():

    print(f"document found: {PDF_PATH}")
    loader = PyPDFLoader(str(PDF_PATH))
    return loader.load()


def get_chunks():
    document = get_document()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=300)
    chunks = splitter.split_documents(documents=document)
    return chunks


def get_embedding_model():
    return HuggingFaceEmbeddings(model_name=env_loader.embedding_model_name)


def get_vector_store():
    chunks = get_chunks()
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=get_embedding_model(),
        collection_name="company_policies",
        persist_directory="./chroma_db",
    )
    print(f"Stored {len(chunks)} chunks in ChromaDB")
    return vector_store


if __name__ == "__main__":
    get_vector_store()
