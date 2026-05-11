import os
import json
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader

load_dotenv()

app = FastAPI()
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
vectorstore = None


class IngestRequest(BaseModel):
    urls: List[str]


class GenerateRequest(BaseModel):
    topic: str
    count: int = 5
    types: List[str] = ["single_choice", "multiple_choice", "text"]
    difficulty: str = "medium"


class Question(BaseModel):
    type: str
    text: str
    points: int
    options: Optional[List[dict]] = None
    config: Optional[dict] = None


class GenerateResponse(BaseModel):
    questions: List[Question]
    source_chunks: List[dict]


@app.post("/ingest")
def ingest(request: IngestRequest):
    global vectorstore
    
    loader = WebBaseLoader(request.urls)
    documents = loader.load()
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = splitter.split_documents(documents)
    
    if vectorstore is None:
        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=persist_dir
        )
    else:
        vectorstore.add_documents(chunks)
    
    return {
        "status": "success",
        "documents": len(documents),
        "chunks": len(chunks)
    }


@app.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest):
    global vectorstore
    
    if vectorstore is None:
        try:
            vectorstore = Chroma(
                persist_directory=persist_dir,
                embedding_function=embeddings
            )
        except:
            raise HTTPException(400, "No content ingested")
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    docs = retriever.invoke(request.topic)
    context = "\n\n".join([d.page_content for d in docs])
    
    prompt = build_prompt(request, context)
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    response = llm.invoke(prompt)
    
    content = response.content.strip()
    if content.startswith("```json"):
        content = content.replace("```json", "").replace("```", "").strip()
    
    questions_data = json.loads(content)
    questions = [Question(**q) for q in questions_data]
    
    sources = [
        {
            "content": d.page_content,
            "source": d.metadata.get("source", ""),
            "title": d.metadata.get("title", "")
        }
        for d in docs[:3]
    ]
    
    return GenerateResponse(questions=questions, source_chunks=sources)


def build_prompt(request: GenerateRequest, context: str) -> str:
    types = ", ".join(request.types)
    
    return f"""Generate {request.count} quiz questions about "{request.topic}" based on this context from Wozku's documentation.

Context:
{context}

Requirements:
- Types: {types}
- Difficulty: {request.difficulty}
- Questions must be answerable from context
- single_choice: 4 options, 1 correct
- multiple_choice: 4-6 options, 2-3 correct
- text: provide expected answer

Return JSON array only:
[
  {{
    "type": "single_choice",
    "text": "Question?",
    "points": 10,
    "options": [
      {{"text": "A", "is_correct": false}},
      {{"text": "B", "is_correct": true}},
      {{"text": "C", "is_correct": false}},
      {{"text": "D", "is_correct": false}}
    ]
  }},
  {{
    "type": "text",
    "text": "Question?",
    "points": 10,
    "config": {{"expected": "answer", "match": "ci"}}
  }}
]"""


@app.get("/health")
def health():
    return {"status": "ok", "vectorstore": vectorstore is not None}
