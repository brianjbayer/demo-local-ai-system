# Python script demonstrating LangChain Retrieval-Augmented Generation (RAG)

import os

# General environment variable handling
def require_env(name: str) -> str:
    """Get Required Environment Variable Value"""
    env_var_value = os.getenv(name)
    if not env_var_value:
        raise RuntimeError(f"{name} is not set")
    return env_var_value.strip()

# - Load/Convert the PDF Documents -
from langchain_community.document_loaders import PyPDFLoader
# Or UnstructuredPDFLoader

def load_documents(data_path, pdf_filename):
    """Loads documents from the specified data path."""
    pdf_path = os.path.join(data_path, pdf_filename)
    loader = PyPDFLoader(pdf_path)
    # loader = UnstructuredPDFLoader(pdf_path) # Alternative
    documents = loader.load()
    print(f"...Loaded {len(documents)} page(s) from PDF {pdf_path}")
    return documents

# - Split the Documents -
from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_documents(documents):
    """Splits documents into smaller chunks."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
    )
    all_splits = text_splitter.split_documents(documents)
    print(f"...Split into {len(all_splits)} chunks")
    return all_splits

# - Document Embedding -
from langchain_ollama import OllamaEmbeddings

def get_embedding_function(server_url, model_name):
    """Initializes the Ollama embedding function."""
    # Ensure Ollama server is running (ollama serve)
    embeddings = OllamaEmbeddings(base_url=server_url, model=model_name)
    print(f"...Initialized RAG Embedding {model_name} model at {server_url}")
    return embeddings

# ChromaDB for Vector Store
from langchain_community.vectorstores import Chroma

def get_vector_store(embedding_function, persist_directory):
    """Initializes or loads the Chroma vector store."""
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_function
    )
    print(f"...Vector store initialized/loaded from: {persist_directory}")
    return vectorstore

# Indexing into Vector Store
def index_documents(chunks, embedding_function, persist_directory):
    """Indexes document chunks into the Chroma vector store."""
    print(f"...Indexing {len(chunks)} chunks...")
    # Use from_documents for initial creation.
    # This will overwrite existing data if the directory exists but isn't a valid Chroma DB.
    # For incremental updates, initialize Chroma first and use vectorstore.add_documents().
    # Per Chroma 0.4.x persistence to disk is automatic
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_function,
        persist_directory=persist_directory
    )
    print(f"...Indexing complete and saved to: {persist_directory}")
    return vectorstore

# - The RAG Chain -
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def create_rag_chain(server_url, vector_store, llm_model_name, context_window=8192):
    """Creates the RAG chain."""
    # Initialize the LLM
    llm = ChatOllama(
        base_url=server_url,
        model=llm_model_name,
        temperature=0, # Lower temperature for more factual RAG answers
        num_ctx=context_window # IMPORTANT: Set context window size
    )
    print(f"...Initialized RAG ChatOllama {llm_model_name} LLM at {server_url}, context window: {context_window}")

    # Create the retriever
    retriever = vector_store.as_retriever(
        search_type="mmr", # Or "similarity"
        search_kwargs={'k': 5, 'fetch_k': 20} # Retrieve top 5 relevant chunks
    )
    print("...Retriever initialized.")

    # Define the prompt template
    template = """Answer the question based ONLY on the following context:
{context}

Question: {question}
"""
    prompt = ChatPromptTemplate.from_template(template)
    print("...Prompt template created.")

    # Define the RAG chain using LCEL
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
| prompt
| llm
| StrOutputParser()
    )
    print("...RAG chain created")
    return rag_chain

def query_rag(chain, question):
    """Queries the RAG chain and prints the response."""
    print("\nQuerying RAG chain...")
    print(f"Question: {question}")
    response = chain.invoke(question)
    print("Response:")
    print(response)

# --- Main ---
if __name__ == "__main__":

    print(f"...1. Load Documents:")
    rag_data_path = require_env("DATA_PATH")
    rag_pdf_filename = require_env("PDF_FILENAME")

    docs = load_documents(rag_data_path, rag_pdf_filename)

    print(f"\n...2. Split Documents:")
    chunks = split_documents(docs)

    print(f"\n...3. Get Embedding Function:")
    ollama_embed_url = require_env("OLLAMA_EMBED_HOST")
    ollama_embed_model = require_env("OLLAMA_EMBED_MODEL")

    embedding_function = get_embedding_function(ollama_embed_url, ollama_embed_model ) # Using Ollama nomic-embed-text

    print(f"\n...4. Index Documents:")
    # (Only needs to be done once per document set)
    # Check if DB exists, if not, index. For simplicity, we might re-index here.
    # A more robust approach would check if indexing is needed.
    chroma_db_path = require_env("CHROMA_PATH")
    print("...Attempting to index documents...")
    vector_store = index_documents(chunks, embedding_function, chroma_db_path)
    # To load existing DB instead:
    # vector_store = get_vector_store(embedding_function, chroma_db_path())

    print(f"\n...5. Create RAG Chain:")
    ollama_llm_url = require_env("OLLAMA_LLM_HOST")
    ollama_llm_model = require_env("OLLAMA_LLM_MODEL")

    rag_chain = create_rag_chain(ollama_llm_url, vector_store, ollama_llm_model)

    print(f"\n...6. Query RAG Chain:")
    query_question = "What is the main topic of the document?" # Replace with a specific question
    query_rag(rag_chain, query_question)

    # query_question_2 = "Summarize the Introduction section." # Another example
    query_question_2 = "Who are the characters?"
    query_rag(rag_chain, query_question_2)
