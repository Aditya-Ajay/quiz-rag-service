# RAG Service

FastAPI microservice for quiz generation using LangChain and RAG.

## Stack

- FastAPI
- LangChain
- ChromaDB (vector store)
- OpenAI (embeddings + LLM)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add `OPENAI_API_KEY` to `.env`

## Run

```bash
uvicorn main:app --port 8001
```

## Endpoints

**POST /ingest** - Load URLs into vector store
```bash
curl -X POST http://localhost:8001/ingest \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://wozku.com/"]}'
```

**POST /generate** - Generate quiz questions
```bash
curl -X POST http://localhost:8001/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Wozku advocacy model",
    "count": 5,
    "types": ["single_choice", "text"],
    "difficulty": "medium"
  }'
```

**GET /health** - Service status

## How It Works

1. Ingest: URLs → text → chunks → embeddings → ChromaDB
2. Generate: Query → retrieve similar chunks → LLM with context → questions
3. Return: Structured questions + source attribution
