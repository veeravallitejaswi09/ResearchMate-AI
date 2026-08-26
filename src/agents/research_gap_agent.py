from rag import llm


def identify_research_gaps(query, context):
    """
    Identify research gaps and open problems from
    the provided research-paper context.
    """

    prompt = f"""
You are ResearchMate AI's Research Gap Agent.

Analyze the provided research papers and identify
potential research gaps.

USER QUESTION:
{query}

RESEARCH PAPER CONTEXT:
{context}

Instructions:

1. Use ONLY the provided research-paper context.
2. Do not use outside knowledge.
3. Do not invent research gaps.
4. Identify limitations, missing areas, unresolved problems,
   contradictions, or areas needing further research.
5. Mention the paper supporting each identified gap when possible.
6. Be precise and concise.

Format your answer as:

## Research Gaps

### Gap 1
**Description:**
...

**Evidence:**
...

### Gap 2
**Description:**
...

**Evidence:**
...

## Open Problems
- ...
- ...

## Potential Future Research
- ...
- ...

## Conclusion
...

ANSWER:
"""

    return llm.invoke(prompt)