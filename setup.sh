#!/bin/bash
cd rag-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
echo "Setup complete. Add OPENAI_API_KEY to rag-service/.env"
echo "Start with: cd rag-service && source venv/bin/activate && uvicorn main:app --port 8001"
