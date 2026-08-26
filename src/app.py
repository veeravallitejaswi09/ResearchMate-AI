import streamlit as st

from agents.orchestrator import run_research
from agents.report_agent import generate_report
from rag import retrieve_documents, add_uploaded_pdf


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="ResearchMate AI",
    page_icon="📚",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.title("📚 ResearchMate AI")

st.write(
    "An AI research assistant for analyzing multiple research papers."
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:

    st.session_state.messages = []


if "processed_files" not in st.session_state:

    st.session_state.processed_files = []


if "research_report" not in st.session_state:

    st.session_state.research_report = None


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.header("📚 Research Papers")


uploaded_files = st.sidebar.file_uploader(
    "Upload research papers",
    type=["pdf"],
    accept_multiple_files=True
)


# ============================================================
# PROCESS UPLOADED PAPERS
# ============================================================

if uploaded_files:

    for uploaded_file in uploaded_files:

        file_name = uploaded_file.name

        # ----------------------------------------------------
        # CHECK WHETHER ALREADY PROCESSED
        # ----------------------------------------------------

        if file_name not in st.session_state.processed_files:

            with st.spinner(
                f"📖 Indexing {file_name}..."
            ):

                try:

                    # ------------------------------------------------
                    # ADD PDF TO RAG
                    # ------------------------------------------------

                    chunks = add_uploaded_pdf(
                        uploaded_file
                    )

                    # ------------------------------------------------
                    # SAVE PROCESSED FILE
                    # ------------------------------------------------

                    st.session_state.processed_files.append(
                        file_name
                    )

                    # ------------------------------------------------
                    # SUCCESS MESSAGE
                    # ------------------------------------------------

                    st.sidebar.success(
                        f"✅ {file_name} indexed successfully "
                        f"({chunks} chunks)"
                    )

                except Exception as e:

                    st.sidebar.error(
                        f"❌ Error processing {file_name}: {e}"
                    )


# ============================================================
# SHOW UPLOADED PAPERS
# ============================================================

if uploaded_files:

    st.sidebar.subheader(
        "Uploaded Papers"
    )

    for uploaded_file in uploaded_files:

        st.sidebar.write(
            f"📄 {uploaded_file.name}"
        )


# ============================================================
# REPORT GENERATION
# ============================================================

st.sidebar.divider()

st.sidebar.subheader(
    "📑 Research Report"
)


if st.sidebar.button(
    "Generate Research Report",
    use_container_width=True
):

    with st.spinner(
        "🔎 Collecting research information..."
    ):

        try:

            # ------------------------------------------------
            # RETRIEVE RESEARCH DOCUMENTS
            # ------------------------------------------------

            documents = retrieve_documents(
                query=(
                    "main findings, "
                    "methodologies, "
                    "research gaps, "
                    "comparison, "
                    "future research directions"
                ),
                top_k=8
            )

            # ------------------------------------------------
            # CHECK DOCUMENTS
            # ------------------------------------------------

            if not documents:

                st.error(
                    "❌ No research papers found. "
                    "Please upload a PDF first."
                )

            else:

                # --------------------------------------------
                # BUILD REPORT CONTEXT
                # --------------------------------------------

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
==================================================
PAPER: {paper}
PAGE: {page}
==================================================

{content}
"""
                    )

                context = "\n\n".join(
                    context_parts
                )

                # --------------------------------------------
                # GENERATE REPORT
                # --------------------------------------------

                report = generate_report(
                    query=(
                        "Generate a comprehensive "
                        "research report across "
                        "the research papers."
                    ),
                    context=context
                )

                # --------------------------------------------
                # SAVE REPORT
                # --------------------------------------------

                st.session_state.research_report = (
                    report
                )

                st.success(
                    "✅ Research report generated successfully."
                )

        except Exception as e:

            st.error(
                f"❌ Report generation failed: {e}"
            )


# ============================================================
# DISPLAY REPORT
# ============================================================

if st.session_state.research_report:

    st.divider()

    st.header(
        "📑 Research Report"
    )

    st.markdown(
        st.session_state.research_report
    )

    st.download_button(
        label="📥 Download Research Report",
        data=st.session_state.research_report,
        file_name="ResearchMate_Report.txt",
        mime="text/plain",
        use_container_width=True
    )


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.write(
            message["content"]
        )

        # ----------------------------------------------------
        # SHOW SOURCES
        # ----------------------------------------------------

        if message["role"] == "assistant":

            sources = message.get(
                "sources",
                []
            )

            if sources:

                with st.expander(
                    "📚 View Sources"
                ):

                    for source in sources:

                        # ------------------------------------
                        # SOURCE CAN BE DICT
                        # ------------------------------------

                        if isinstance(
                            source,
                            dict
                        ):

                            paper = source.get(
                                "paper",
                                "Unknown paper"
                            )

                            page = source.get(
                                "page",
                                "Unknown"
                            )

                        # ------------------------------------
                        # SOURCE CAN BE DOCUMENT
                        # ------------------------------------

                        else:

                            paper = source.metadata.get(
                                "paper",
                                "Unknown paper"
                            )

                            page = source.metadata.get(
                                "page",
                                "Unknown"
                            )

                        st.write(
                            f"📄 **{paper}** "
                            f"— Page {page}"
                        )


# ============================================================
# CHAT INPUT
# ============================================================

query = st.chat_input(
    "Ask a question about the research papers..."
)


# ============================================================
# PROCESS QUESTION
# ============================================================

if query:

    # --------------------------------------------------------
    # SAVE USER MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": query
        }
    )

    # --------------------------------------------------------
    # DISPLAY USER MESSAGE
    # --------------------------------------------------------

    with st.chat_message(
        "user"
    ):

        st.write(
            query
        )

    # --------------------------------------------------------
    # GENERATE ANSWER
    # --------------------------------------------------------

    with st.chat_message(
        "assistant"
    ):

        with st.spinner(
            "🔎 ResearchMate is thinking..."
        ):

            try:

                result = run_research(
                    query
                )

                # --------------------------------------------
                # HANDLE RESULT
                # --------------------------------------------

                if isinstance(
                    result,
                    dict
                ):

                    answer = result.get(
                        "answer",
                        "No answer generated."
                    )

                    sources = result.get(
                        "sources",
                        []
                    )

                else:

                    answer = str(
                        result
                    )

                    sources = []

            except Exception as e:

                answer = (
                    "Sorry, an error occurred "
                    "while processing your question."
                )

                sources = []

                st.error(
                    f"❌ Error: {e}"
                )

        # ----------------------------------------------------
        # DISPLAY ANSWER
        # ----------------------------------------------------

        st.write(
            answer
        )

        # ----------------------------------------------------
        # DISPLAY SOURCES
        # ----------------------------------------------------

        if sources:

            with st.expander(
                "📚 View Sources"
            ):

                for source in sources:

                    if isinstance(
                        source,
                        dict
                    ):

                        paper = source.get(
                            "paper",
                            "Unknown paper"
                        )

                        page = source.get(
                            "page",
                            "Unknown"
                        )

                    else:

                        paper = source.metadata.get(
                            "paper",
                            "Unknown paper"
                        )

                        page = source.metadata.get(
                            "page",
                            "Unknown"
                        )

                    st.write(
                        f"📄 **{paper}** "
                        f"— Page {page}"
                    )

    # --------------------------------------------------------
    # SAVE ASSISTANT MESSAGE
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources
        }
    )