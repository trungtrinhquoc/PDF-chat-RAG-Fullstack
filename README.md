# PDF-chat-RAG-Fullstack

A fullstack RAG (Retrieval Augmented Generation) application for chatting with PDF documents.

## Features

- 📄 Upload and process PDF documents
- 💬 Chat interface with streaming responses
- 🔍 Vector-based document retrieval using PGVector
- 💾 Conversation history with session management
- 🚀 Built with FastAPI, React, and LangChain

## Tech Stack

- **Backend**: FastAPI, LangChain, LangServe
- **Frontend**: React, TypeScript, Tailwind CSS
- **Database**: PostgreSQL with PGVector
- **LLM**: Google Gemini 2.0 Flash
- **Embeddings**: Google Generative AI (text-embedding-004)

## Installation

### Prerequisites

- Python 3.11
- Node.js and npm
- PostgreSQL with PGVector extension
- Google API Key

### Backend Setup

1. Install dependencies:
```bash
poetry install
```

2. Create a `.env` file with the following variables:
```
GOOGLE_API_KEY=your_google_api_key
DATABASE_RAG_SYNC=postgresql://user:password@localhost:5432/dbname
DATABASE_HISTORY_ASYNC=postgresql+asyncpg://user:password@localhost:5432/dbname
```

3. Run the backend:
```bash
uvicorn app.server:app --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

## Usage

1. Upload PDF files through the web interface
2. Click "Load and Process PDFs" to process and index documents
3. Start chatting with your documents!

## Project Structure

```
├── app/
│   ├── rag_chain.py      # RAG chain logic
│   └── server.py         # FastAPI server
├── frontend/             # React frontend
├── rag-data-loader/      # PDF processing script
└── pdf-documents/        # PDF storage directory
```
