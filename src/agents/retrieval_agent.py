from rag import retriever


# ============================================================
# RETRIEVE RELEVANT DOCUMENTS
# ============================================================

def retrieve_relevant_documents(query, top_k=8):
    """
    Retrieve relevant documents from the vector database.

    The function tries to ensure that multiple papers are
    represented when the user asks for comparisons,
    research gaps, literature reviews, or reports.
    """

    # --------------------------------------------------------
    # GET MORE DOCUMENTS THAN WE FINALLY NEED
    # --------------------------------------------------------

    search_k = max(
        top_k * 3,
        15
    )

    # --------------------------------------------------------
    # RETRIEVE DOCUMENTS
    # --------------------------------------------------------

    documents = retriever.vectorstore.similarity_search(
        query,
        k=search_k
    )

    # --------------------------------------------------------
    # CHECK IF NOTHING WAS FOUND
    # --------------------------------------------------------

    if not documents:

        return []

    # --------------------------------------------------------
    # DETECT MULTI-PAPER QUESTIONS
    # --------------------------------------------------------

    query_lower = query.lower()

    multi_paper_keywords = [
        "compare",
        "comparison",
        "compare papers",
        "compare the papers",
        "between the papers",
        "across papers",
        "across the papers",
        "both papers",
        "all papers",
        "multiple papers",
        "literature review",
        "research gaps",
        "research gap",
        "future research",
        "future work",
        "overall findings",
        "summarize the papers",
        "summarise the papers",
        "analyze the papers",
        "analyse the papers"
    ]

    is_multi_paper_query = any(
        keyword in query_lower
        for keyword in multi_paper_keywords
    )

    # --------------------------------------------------------
    # NORMAL QUESTION
    # --------------------------------------------------------

    if not is_multi_paper_query:

        selected_documents = documents[:top_k]

    # --------------------------------------------------------
    # MULTI-PAPER QUESTION
    # --------------------------------------------------------

    else:

        # ----------------------------------------------------
        # GROUP DOCUMENTS BY PAPER
        # ----------------------------------------------------

        papers = {}

        for doc in documents:

            paper = doc.metadata.get(
                "paper",
                "Unknown"
            )

            if paper not in papers:

                papers[paper] = []

            papers[paper].append(
                doc
            )

        # ----------------------------------------------------
        # SELECT DOCUMENTS FROM EACH PAPER
        # ----------------------------------------------------

        selected_documents = []

        paper_names = list(
            papers.keys()
        )

        # First collect at least one chunk from
        # every available paper.
        for paper in paper_names:

            if papers[paper]:

                selected_documents.append(
                    papers[paper][0]
                )

        # ----------------------------------------------------
        # ADD MORE RELEVANT DOCUMENTS
        # ----------------------------------------------------

        for doc in documents:

            if len(selected_documents) >= top_k:

                break

            if doc not in selected_documents:

                selected_documents.append(
                    doc
                )

    # --------------------------------------------------------
    # CONVERT TO EXPECTED FORMAT
    # --------------------------------------------------------

    results = []

    for doc in selected_documents:

        results.append(
            {
                "document": doc.page_content,

                "paper": doc.metadata.get(
                    "paper",
                    "Unknown"
                ),

                "page": doc.metadata.get(
                    "page",
                    "Unknown"
                )
            }
        )

    return results