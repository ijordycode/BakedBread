import os
import streamlit as st
import yaml
from pypdf import PdfReader

# --- LangChain imports ---
from langchain.chat_models import ChatOpenAI  # <-- OpenAI chat LLM
from langchain.chains import RetrievalQA
from langchain.vectorstores import Chroma
from langchain.embeddings.openai import OpenAIEmbeddings

# -------------------------------
# Load YAML Config
# -------------------------------
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

OPENAI_API_KEY = config.get("openai_api_key")
EMBED_MODEL = config.get("embedding_model", "text-embedding-3-large")
CHAT_MODEL = config.get("chat_model", "gpt-4o-mini")
CHUNK_SIZE = config.get("chunk_size", 800)
CHUNK_OVERLAP = config.get("chunk_overlap", 100)

# -------------------------------
# Initialize LangChain OpenAI embeddings
# -------------------------------
# You could swap OpenAIEmbeddings with any other embedding class here:
# - For local models: HuggingFaceEmbeddings, SentenceTransformersEmbeddings, etc.
embeddings = OpenAIEmbeddings(
    model=EMBED_MODEL,
    openai_api_key=OPENAI_API_KEY
)

# -------------------------------
# Initialize or load Chroma vector store
# -------------------------------
# Chroma persists embeddings locally
vectordb = Chroma(
    persist_directory="chroma",
    embedding_function=embeddings
)

# -------------------------------
# Initialize Streamlit UI
# -------------------------------
st.title("📚 LangChain RAG Chatbot (OpenAI)")

# PDF upload
uploaded_files = st.file_uploader(
    "Upload PDF research papers", type=["pdf"], accept_multiple_files=True
)

if uploaded_files:
    for file in uploaded_files:
        pdf_reader = PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""

        # Chunk text
        chunks = [
            text[i:i + CHUNK_SIZE]
            for i in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP)
        ]

        # Add chunks to Chroma vector store
        ids = [f"{file.name}_{i}" for i in range(len(chunks))]
        vectordb.add_documents(
            documents=chunks,
            ids=ids
        )

    vectordb.persist()
    st.success("PDFs successfully ingested into ChromaDB!")

# -------------------------------
# Create LangChain RetrievalQA chain
# -------------------------------
# By default uses OpenAI, but can swap LLM here
llm = ChatOpenAI(
    model_name=CHAT_MODEL,
    openai_api_key=OPENAI_API_KEY,
    temperature=0
)

# -------------------------------
# Create RAG chain with retriever
# --------------------
