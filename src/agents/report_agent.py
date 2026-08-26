from rag import llm


# ============================================================
# REPORT GENERATION
# ============================================================

def generate_report(query, context):
    """
    Generate a structured research report using
    only the retrieved research-paper context.
    """

    # --------------------------------------------------------
    # CHECK CONTEXT
    # --------------------------------------------------------

    if not context or not context.strip():

        return (
            "I couldn't find enough information "
            "in the research papers."
        )

    # --------------------------------------------------------
    # LIMIT CONTEXT SIZE
    # --------------------------------------------------------
    # Prevent sending an extremely large prompt
    # to Ollama.

    MAX_CONTEXT_LENGTH = 12000

    if len(context) > MAX_CONTEXT_LENGTH:

        context = context[
            :MAX_CONTEXT_LENGTH
        ]

    # --------------------------------------------------------
    # BUILD PROMPT
    # --------------------------------------------------------

    prompt = f"""
You are ResearchMate AI's Report Generation Agent.

Create a structured academic research report using
ONLY the research-paper context provided below.

USER REQUEST:
{query}

RESEARCH PAPER CONTEXT:
{context}

IMPORTANT RULES:

1. Use ONLY the information provided in the context.
2. Do NOT use outside knowledge.
3. Do NOT invent facts, results, statistics, or citations.
4. Clearly distinguish information from different papers.
5. Keep the report academic and concise.
6. Mention paper names when relevant.
7. If information for a section is not available,
   explicitly say that it was not available in the
   provided research papers.
8. Do not make unsupported claims.

Generate the report using exactly this structure:

# Research Report

## 1. Executive Summary

Give a concise overview of the research papers.

## 2. Introduction

Explain the main research topic discussed
in the provided papers.

## 3. Key Findings

Explain the important findings supported
by the papers.

## 4. Methodologies

Describe the research approaches,
methods, models, or methodologies
mentioned in the papers.

## 5. Comparison

Compare the important aspects of the
research papers.

## 6. Research Gaps

Identify limitations, unanswered questions,
or research gaps explicitly supported by
the provided papers.

## 7. Future Research Directions

Mention future research directions that
are supported by the provided context.

## 8. Conclusion

Provide a concise conclusion based only
on the research papers.

## 9. Sources

List the names of the research papers
used to prepare this report.

REPORT:
"""

    # --------------------------------------------------------
    # GENERATE REPORT
    # --------------------------------------------------------

    try:

        report = llm.invoke(
            prompt
        )

        # ----------------------------------------------------
        # HANDLE EMPTY RESPONSE
        # ----------------------------------------------------

        if not report:

            return (
                "The report generation model "
                "returned an empty response."
            )

        return str(report)

    except Exception as e:

        return (
            "❌ Report generation failed.\n\n"
            f"Error: {str(e)}"
        )