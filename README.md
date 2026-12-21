# YCCE Assistant — AI-Powered College Information Chatbot

An AI-powered information assistant built for **Yeshwantrao Chavan College of Engineering (YCCE), Nagpur**. The chatbot uses Retrieval-Augmented Generation (RAG) to provide accurate, context-aware answers to questions about departments, faculty, academic programs, syllabus, fee structures, and institutional information.

Built using **FastAPI, Python, PostgreSQL, pgvector, Sentence Transformers, and Groq LLM**.

---

## Overview

Finding relevant college information often requires navigating multiple webpages, departmental portals, and PDF documents. **YCCE Assistant** simplifies this process by bringing institutional information into a single conversational interface.

Users can ask natural-language questions and receive responses generated from retrieved institutional documents.

The system retrieves relevant information from its knowledge base before generating an answer, helping minimize hallucinations and keeping responses grounded in available sources.

## Features

- **Retrieval-Augmented Generation (RAG):** Generates answers using relevant institutional information retrieved from the knowledge base.
- **Semantic Search:** Uses vector embeddings and similarity search to understand the meaning behind user queries.
- **Source-Aware Responses:** Returns relevant source URLs alongside generated answers.
- **Automated Web Scraping:** Collects information from YCCE departmental and institutional webpages.
- **PDF Information Extraction:** Extracts text and tables from syllabus and fee-structure PDFs.
- **Department-Wise Knowledge Base:** Maintains department labels and source metadata for retrieved information.
- **Context-Grounded AI Responses:** Instructs the LLM to avoid inventing information unavailable in the knowledge base.
- **Interactive Chat Interface:** Provides a modern conversational UI with Markdown-formatted responses, suggested questions, and clickable source links.
- **Batch Embedding Pipeline:** Processes and stores document embeddings efficiently in PostgreSQL.

## How It Works

The application follows a Retrieval-Augmented Generation (RAG) architecture with two major workflows.

### 1. Knowledge Ingestion Pipeline

1. The scraper visits configured YCCE departmental and institutional webpages.
2. It follows eligible internal links and extracts relevant text and tables.
3. PDF documents are downloaded and processed using PDF extraction utilities.
4. Extracted content is cleaned and divided into smaller text chunks.
5. Sentence Transformers generates vector embeddings for each chunk.
6. Document chunks, embeddings, department labels, and source URLs are stored in PostgreSQL using pgvector.

### 2. Query Processing Pipeline

1. A user submits a question through the chatbot interface.
2. The FastAPI backend receives the query.
3. The query is converted into a vector embedding.
4. pgvector performs cosine-distance similarity search to retrieve the top 20 relevant document chunks.
5. Retrieved information is assembled into contextual information with source metadata.
6. The context and user query are passed to the Groq API using Llama 3.3 70B.
7. The LLM generates a context-grounded response.
8. The answer and source URLs are returned to the frontend.

### System Architecture

\`\`\`mermaid
flowchart TD
    A[YCCE Websites and PDF Documents]
    A --> B[Web Scraper and PDF Parser]
    B --> C[Text Cleaning and Chunking]
    C --> D[Sentence Transformers]
    D --> E[(PostgreSQL + pgvector)]

    U[User] --> F[Chatbot Interface]
    F --> G[FastAPI Backend]
    G --> H[Query Embedding]
    H --> E
    E --> I[Similarity Search - Top 20]
    I --> J[Context Construction]
    J --> K[Groq API - Llama 3.3 70B]
    K --> G
    G --> F
    F --> U
\`\`\`

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend | Python, FastAPI | API development and request handling |
| LLM | Groq API – Llama 3.3 70B | Context-aware answer generation |
| Embeddings | Sentence Transformers | Converts text into vector representations |
| Embedding Model | all-MiniLM-L6-v2 | Generates 384-dimensional embeddings |
| Database | PostgreSQL | Stores document chunks and metadata |
| Vector Database | pgvector | Semantic similarity search |
| ORM | SQLAlchemy | Database operations and document management |
| Web Scraping | BeautifulSoup4, Requests | Extracts information from institutional websites |
| PDF Processing | pdfplumber | Extracts text and tables from PDF documents |
| Frontend | HTML, CSS, JavaScript | Interactive chatbot interface |
| Markdown Rendering | Marked.js | Displays formatted AI responses |
| Containerization | Docker, Docker Compose | Runs the PostgreSQL + pgvector database |
| Configuration | python-dotenv | Environment variable management |

## Project Structure

\`\`\`text
YCCE-Chatbot/
│
├── app/
│   ├── __init__.py
│   ├── db.py                 # Database connection and operations
│   ├── embedder.py           # Sentence Transformers embedding model
│   ├── models.py             # Database models
│   ├── pdf_parser.py         # PDF extraction and processing
│   ├── retrieval.py          # Semantic similarity search
│   └── scraper.py            # Web scraping utilities
│
├── data/
│   ├── comp_tech_department_info.txt
│   └── fees_structure.txt
│
├── docker/
│   └── init.sql              # Database initialization and pgvector setup
│
├── chatbot_ui.html           # Frontend chatbot interface
├── main.py                  # FastAPI application
├── deep_scraper.py          # Deep website crawler and PDF scraper
├── deep_ingest.py           # Knowledge base ingestion pipeline
├── ingest.py                # Ingestion entry point
├── requirements.txt         # Python dependencies
├── docker-compose.yml       # PostgreSQL + pgvector configuration
└── README.md
\`\`\`

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.10+
- Docker Desktop
- Git
- Groq API Key

### 1. Clone the Repository

\`\`\`bash
git clone https://github.com/NehalM04/YCCE-Chatbot.git
cd YCCE-Chatbot
\`\`\`

### 2. Create a Virtual Environment

**Windows:**

\`\`\`bash
python -m venv .venv
.venv\\Scripts\\activate
\`\`\`

**Linux / macOS:**

\`\`\`bash
python3 -m venv .venv
source .venv/bin/activate
\`\`\`

### 3. Install Dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 4. Start PostgreSQL with pgvector

\`\`\`bash
docker compose up -d db
\`\`\`

This starts the PostgreSQL database with the pgvector extension enabled.

### 5. Configure Environment Variables

Create a `.env` file in the project root.

\`\`\`env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_DB_PASSWORD@localhost:5432/chatbot
GROQ_API_KEY=your_groq_api_key
\`\`\`

Replace the placeholders with your actual database credentials and Groq API key.

### 6. Ingest the Knowledge Base

Run the following command:

\`\`\`bash
python deep_ingest.py
\`\`\`

This process:

- Scrapes configured YCCE webpages.
- Extracts information from PDFs.
- Processes local department documents.
- Generates vector embeddings.
- Stores the processed information in PostgreSQL.

**Note:** The current ingestion script clears existing document records before re-ingestion.

### 7. Start the Application

Run the FastAPI server:

\`\`\`bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
\`\`\`

Open your browser and visit:

**http://localhost:8000**

Your YCCE Assistant chatbot is now ready to use.

---

## API Reference

### GET /

Serves the chatbot frontend.

### POST /chat

Accepts a user question and returns an AI-generated answer with source URLs.

**Request:**

\`\`\`json
{
  "question": "Who is the HOD of AI and Data Science?"
}
\`\`\`

**Response:**

\`\`\`json
{
  "answer": "The answer generated using retrieved institutional information.",
  "sources": [
    "https://ycce.edu/artificial-intelligence-and-data-science/"
  ]
}
\`\`\`

Interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Knowledge Sources

The chatbot's knowledge base is built using information collected from official YCCE resources, departmental webpages, institutional documents, and PDF files.
The system is designed to support future expansion by incorporating additional institutional webpages and academic documents into its knowledge base.

---

**Developed for Yeshwantrao Chavan College of Engineering (YCCE), Nagpur.**
