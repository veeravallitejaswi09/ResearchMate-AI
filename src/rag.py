from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_ollama import OllamaLLM


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PAPERS_DIR = BASE_DIR / "data" / "papers"
DB_PATH = BASE_DIR / "data" / "chroma_db"

PAPERS_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH.mkdir(parents=True, exist_ok=True)


# ============================================================
# EMBEDDINGS
# ============================================================

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# ============================================================
# VECTOR DATABASE
# ============================================================

vectorstore = Chroma(
    persist_directory=str(DB_PATH),
    embedding_function=embeddings
)


# ============================================================
# RETRIEVER
# ============================================================

retriever = vectorstore.as_retriever(
    search_kwargs={
        "k": 5
    }
)


# ============================================================
# LLM
# ============================================================

llm = OllamaLLM(
    model="llama3.2"
)


# ============================================================
# ADD UPLOADED PDF
# ============================================================

def add_uploaded_pdf(uploaded_file):
    """
    Accepts a Streamlit UploadedFile object.

    Steps:
    1. Save uploaded PDF to data/papers
    2. Load PDF
    3. Split into chunks
    4. Add metadata
    5. Store chunks in Chroma

    Returns:
        Number of chunks added
    """

    # --------------------------------------------------------
    # SAVE PDF
    # --------------------------------------------------------

    pdf_path = PAPERS_DIR / uploaded_file.name

    with open(pdf_path, "wb") as file:

        file.write(
            uploaded_file.getbuffer()
        )

    # --------------------------------------------------------
    # LOAD PDF
    # --------------------------------------------------------

    loader = PyPDFLoader(
        str(pdf_path)
    )

    documents = loader.load()

    # --------------------------------------------------------
    # SPLIT DOCUMENTS
    # --------------------------------------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(
        documents
    )

    # --------------------------------------------------------
    # ADD METADATA
    # --------------------------------------------------------

    for chunk in chunks:

        chunk.metadata["paper"] = (
            uploaded_file.name
        )

        # PyPDFLoader pages start at 0.
        # Convert them to normal page numbers.
        if "page" in chunk.metadata:

            chunk.metadata["page"] = (
                chunk.metadata["page"] + 1
            )

    # --------------------------------------------------------
    # ADD TO CHROMA
    # --------------------------------------------------------

    if chunks:

        vectorstore.add_documents(
            chunks
        )

    return len(chunks)


# ============================================================
# RETRIEVE DOCUMENTS
# ============================================================

def retrieve_documents(
    query,
    top_k=5
):
    """
    Retrieve LangChain Document objects
    from Chroma.

    IMPORTANT:
    This function returns Document objects,
    NOT dictionaries.
    """

    documents = vectorstore.similarity_search(
        query,
        k=top_k
    )

    return documents


# ============================================================
# ASK QUESTION
# ============================================================

def ask_question(query):
    """
    Retrieve relevant research paper chunks
    and generate an answer using Ollama.
    """

    documents = retrieve_documents(
        query,
        top_k=5
    )

    # --------------------------------------------------------
    # NO DOCUMENTS
    # --------------------------------------------------------

    if not documents:

        return (
            "I couldn't find the answer "
            "in the research papers."
        )

    # --------------------------------------------------------
    # BUILD CONTEXT
    # --------------------------------------------------------

    context_parts = []

    for document in documents:

        paper = document.metadata.get(
            "paper",
            "Unknown paper"
        )

        page = document.metadata.get(
            "page",
            "Unknown"
        )

        content = document.page_content

        context_parts.append(
            f"""
PAPER: {paper}
PAGE: {page}

{content}
"""
        )

    context = "\n\n".join(
        context_parts
    )

    # --------------------------------------------------------
    # PROMPT
    # --------------------------------------------------------

    prompt = f"""
You are ResearchMate AI, an AI research assistant.

Answer the user's question using ONLY the
research paper context provided below.

Do not use outside knowledge.

If the answer cannot be found in the
research paper context, say:

"I couldn't find the answer in the research papers."

RESEARCH PAPER CONTEXT:
{context}

USER QUESTION:
{query}

ANSWER:
"""

    # --------------------------------------------------------
    # GENERATE ANSWER
    # --------------------------------------------------------

    answer = llm.invoke(
        prompt
    )

    return answer