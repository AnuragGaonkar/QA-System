# QA-System

A document-based Question Answering (QA) system that uses a **Retrieval-Augmented Generation (RAG)** architecture to extract precise, context-aware answers from multi-document corpora. Built as an NLP mini-project, the system is inspired by recent research on RAG-based document QA and adapts it for local, privacy-focused deployment.

## Overview

Traditional QA systems either rely on manual, error-prone document processing or on large language models that hallucinate answers when they lack grounding context. This project solves that problem by combining a **retrieval mechanism** with a **generative model**: relevant chunks of your documents are retrieved via semantic search and fed to an LLM, which then generates an accurate, grounded response.

**Objective:** Multi-document research paper / QA assistance system
**Approach:** RAG-based architecture (retrieval → augmentation → generation)
**Model:** Ollama mini LLM (local deployment)

## How It Works

1. **Document Processing** — PDFs/documents are uploaded and split into text chunks, which are converted into embeddings.
2. **Vector Storage** — Embeddings are stored in a FAISS vector database for fast similarity search.
3. **Query Processing** — A user's question is embedded and compared against stored document embeddings via semantic search.
4. **Context Retrieval** — The most relevant chunks are retrieved and ranked.
5. **Answer Generation** — The retrieved context is passed to an LLM, which generates a natural-language, context-grounded answer.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Create React App) |
| Backend | Python |
| LLM | Ollama (local deployment) |
| Vector Database | FAISS |
| Orchestration | LangChain |

## Project Structure

```
QA-System/
├── backend/        # Python backend: document processing, embeddings, retrieval, LLM integration
├── public/          # Static frontend assets
├── src/             # React frontend source code
├── .vscode/         # Editor configuration
├── package.json     # Frontend dependencies and scripts
└── README.md
```

## Getting Started

### Prerequisites

- Node.js and npm
- Python 3.9+
- [Ollama](https://ollama.com) installed and running locally

### Frontend Setup

```bash
npm install
npm start
```

This runs the React app in development mode at [http://localhost:3000](http://localhost:3000).

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

> Make sure Ollama is running locally and the required model is pulled before starting the backend, e.g.:
> ```bash
> ollama pull <model-name>
> ```

## Key Features

- **Hybrid retrieval + generation architecture** that minimizes hallucinated answers
- **Semantic search** over document embeddings using cosine similarity
- **Chunking strategy** optimized for context preservation
- **Local, privacy-focused deployment** via Ollama instead of cloud-based LLM APIs
- **Multi-document support** for answering questions across an entire corpus, not just a single file

## Design Trade-offs

This project adapts ideas from cloud-based RAG implementations (e.g., using GPT-3.5-turbo) to a **local, resource-efficient** setup using a smaller Ollama model. This trades some raw performance for privacy, cost-efficiency, and offline usability.

## Future Enhancements

- Real-time document processing
- Multi-modal document support (images, tables)
- Continuous learning from user feedback
- Deeper integration with research workflows


## Acknowledgements

This project's RAG architecture is inspired by *"Retrieval-Augmented Generation Approach: Document Question Answering using Large Language Model"* (Muludi et al., 2024, Darmajaya Informatics and Business Institute).
