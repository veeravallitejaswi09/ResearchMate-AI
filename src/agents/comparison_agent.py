from rag import llm


def compare_papers(query, context):
    """
    Compare information retrieved from multiple
    research papers.
    """

    prompt = f"""
You are ResearchMate AI's Comparison Agent.

Compare the research papers using ONLY the provided context.

USER QUESTION:
{query}

RESEARCH PAPER CONTEXT:
{context}

Instructions:

1. Identify the papers discussed in the context.
2. Compare their key points.
3. Highlight similarities.
4. Highlight differences.
5. Do not use outside knowledge.
6. Do not invent information.
7. If the context is insufficient, say so.

Format the answer as:

## Comparison

| Aspect | Paper 1 | Paper 2 |
|---|---|---|
| Main Focus | | |
| Key Findings | | |
| Challenges | | |
| Important Points | | |

## Similarities
- ...

## Differences
- ...

## Conclusion
...

ANSWER:
"""

    return llm.invoke(prompt)