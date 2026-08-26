from .retrieval_agent import retrieve_relevant_documents
from .research_agent import generate_answer
from .comparison_agent import compare_papers
from .research_gap_agent import identify_research_gaps
from .report_agent import generate_report


# ============================================================
# QUESTION TYPE DETECTION
# ============================================================

def is_report_question(query):

    keywords = [
        "generate report",
        "create report",
        "research report",
        "write report",
        "generate a report",
        "create a report",
        "literature review",
        "generate literature review",
        "create literature review"
    ]

    query = query.lower()

    return any(
        keyword in query
        for keyword in keywords
    )


def is_research_gap_question(query):

    keywords = [
        "research gap",
        "research gaps",
        "gap in research",
        "gaps in research",
        "future research",
        "future work",
        "open problem",
        "open problems",
        "limitations",
        "limitation",
        "what is missing",
        "what are the gaps"
    ]

    query = query.lower()

    return any(
        keyword in query
        for keyword in keywords
    )


def is_comparison_question(query):

    keywords = [
        "compare",
        "comparison",
        "difference",
        "differences",
        "similarities",
        "similar",
        "versus",
        "vs"
    ]

    query = query.lower()

    return any(
        keyword in query
        for keyword in keywords
    )


# ============================================================
# EXTRACT DOCUMENT INFORMATION
# ============================================================

def extract_document_info(item):
    """
    Handles different retrieval formats safely.

    Supported formats:

    1. LangChain Document
    2. Dictionary containing a Document
    3. Dictionary containing text
    4. Plain string
    """

    document = None
    paper = "Unknown paper"
    page = "Unknown"

    # --------------------------------------------------------
    # CASE 1: DICTIONARY
    # --------------------------------------------------------

    if isinstance(item, dict):

        document = item.get(
            "document",
            ""
        )

        paper = item.get(
            "paper",
            "Unknown paper"
        )

        page = item.get(
            "page",
            "Unknown"
        )

    # --------------------------------------------------------
    # CASE 2: LANGCHAIN DOCUMENT
    # --------------------------------------------------------

    elif hasattr(item, "page_content"):

        document = item

        metadata = getattr(
            item,
            "metadata",
            {}
        )

        paper = metadata.get(
            "paper",
            "Unknown paper"
        )

        page = metadata.get(
            "page",
            "Unknown"
        )

    # --------------------------------------------------------
    # CASE 3: PLAIN STRING
    # --------------------------------------------------------

    elif isinstance(item, str):

        document = item

    # --------------------------------------------------------
    # UNKNOWN FORMAT
    # --------------------------------------------------------

    else:

        document = str(item)

    # ========================================================
    # EXTRACT TEXT
    # ========================================================

    if hasattr(
        document,
        "page_content"
    ):

        text = document.page_content

    else:

        text = str(document)

    return text, paper, page


# ============================================================
# MAIN ORCHESTRATOR
# ============================================================

def run_research(query):

    # --------------------------------------------------------
    # STEP 1: RETRIEVE RELEVANT DOCUMENTS
    # --------------------------------------------------------

    documents = retrieve_relevant_documents(
        query,
        top_k=8
    )

    # --------------------------------------------------------
    # NO RESULTS
    # --------------------------------------------------------

    if not documents:

        return {
            "answer": (
                "I couldn't find the answer "
                "in the research papers."
            ),
            "sources": []
        }

    # --------------------------------------------------------
    # STEP 2: BUILD CONTEXT
    # --------------------------------------------------------

    context_parts = []
    sources = []

    for item in documents:

        # ----------------------------------------------------
        # SAFELY EXTRACT DOCUMENT DATA
        # ----------------------------------------------------

        document_text, paper, page = (
            extract_document_info(item)
        )

        # ----------------------------------------------------
        # SKIP EMPTY DOCUMENTS
        # ----------------------------------------------------

        if not document_text.strip():

            continue

        # ----------------------------------------------------
        # ADD TO CONTEXT
        # ----------------------------------------------------

        context_parts.append(
            f"""
[Paper: {paper}]
[Page: {page}]

{document_text}
"""
        )

        # ----------------------------------------------------
        # ADD SOURCE
        # ----------------------------------------------------

        source = {
            "paper": paper,
            "page": page
        }

        if source not in sources:

            sources.append(
                source
            )

    # --------------------------------------------------------
    # BUILD FINAL CONTEXT
    # --------------------------------------------------------

    context = "\n\n".join(
        context_parts
    )

    # --------------------------------------------------------
    # CHECK CONTEXT
    # --------------------------------------------------------

    if not context.strip():

        return {
            "answer": (
                "I couldn't find useful content "
                "in the research papers."
            ),
            "sources": []
        }

    # ========================================================
    # STEP 3: SELECT APPROPRIATE AGENT
    # ========================================================

    # --------------------------------------------------------
    # REPORT AGENT
    # --------------------------------------------------------

    if is_report_question(query):

        answer = generate_report(
            query,
            context
        )

    # --------------------------------------------------------
    # RESEARCH GAP AGENT
    # --------------------------------------------------------

    elif is_research_gap_question(query):

        answer = identify_research_gaps(
            query,
            context
        )

    # --------------------------------------------------------
    # COMPARISON AGENT
    # --------------------------------------------------------

    elif is_comparison_question(query):

        answer = compare_papers(
            query,
            context
        )

    # --------------------------------------------------------
    # GENERAL RESEARCH AGENT
    # --------------------------------------------------------

    else:

        answer = generate_answer(
            query,
            context
        )

    # ========================================================
    # STEP 4: RETURN RESULT
    # ========================================================

    return {
        "answer": answer,
        "sources": sources
    }