# 📚 ResearchMate AI

ResearchMate AI is a multi-agent RAG-based research assistant that helps users analyze multiple research papers, ask questions, compare papers, identify research gaps, and generate structured research reports.

## 🚀 Features

- 📄 Upload multiple research papers in PDF format
- 🔎 Semantic search using Retrieval-Augmented Generation (RAG)
- 💬 Ask questions about uploaded research papers
- 📊 Compare multiple research papers
- 🔬 Identify research gaps and open problems
- 📑 Generate structured research reports
- 📚 Display source papers and page references
- 🤖 Multi-agent research workflow
- 🗃️ ChromaDB vector database
- 🦙 Local LLM inference using Ollama

## 🏗️ Architecture

```text
                    ResearchMate AI
                           |
                     Streamlit UI
                           |
                     User Question
                           |
                     Orchestrator
                           |
          +----------------+----------------+
          |                |                |
          ↓                ↓                ↓
    Research Agent   Comparison Agent   Research Gap Agent
          |                |                |
          +----------------+----------------+
                           |
                    Retrieval Agent
                           |
                       ChromaDB
                           |
                 HuggingFace Embeddings
                           |
                    Research Papers
                           |
                      Ollama LLM
## 🖥️ Application Screenshots

### Home Screen

![Home Screen](screenshots/Home1.png)

### PDF Upload

![PDF Upload](screenshots/Home2.png)

### Research Chat

![Research Chat](screenshots/Chat.png)

### Paper Comparison

![Paper Comparison](screenshots/Comparison.png)

### Research Report

![Research Report](screenshots/Report.png)