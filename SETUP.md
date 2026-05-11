# Python RAG Service Setup

## Requirements

- **Python 3.11 or 3.12** (Python 3.14 is not yet supported by some dependencies)
- OpenAI API key

## Quick Setup

```bash
# Check Python version
python3 --version  # Should be 3.11.x or 3.12.x

# If you have Python 3.14, install Python 3.12:
# brew install python@3.12  # macOS
# Then use python3.12 instead of python3

cd rag-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Add OpenAI key to `.env`:
```
OPENAI_API_KEY=sk-proj-...
```

## Start Service

```bash
cd rag-service
source venv/bin/activate
uvicorn main:app --port 8001
```

## Ingest Content

```bash
curl -X POST http://localhost:8001/ingest \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://wozku.com/", "https://wozku.com/about-us"]}'
```

## Test

```bash
curl http://localhost:8001/health
```

Should return: `{"status":"ok","vectorstore":true}`
