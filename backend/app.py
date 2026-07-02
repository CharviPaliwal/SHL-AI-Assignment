from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

from services.catalog import load_catalog
from services.retrieval import search
from services.llm import ask_llm

app = FastAPI(title="SHL Assessment Recommender")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/catalog")
def catalog():
    data = load_catalog()
    return {
        "count": len(data),
        "first_item": data[0]
    }


@app.post("/chat")
def chat(request: ChatRequest):
    import pdb; pdb.set_trace()
    results = search(request.messages[-1].content)

    if len(results) == 0:
        return {
            "success": False,
            "reply": "No matching assessments were found."
        }

    reply = ask_llm(
        request.messages[-1].content,
        results,
    )

    return {
        "success": True,
        "query": request.messages[-1].content,
        "reply": reply,
        "recommendations": results,
        "count": len(results)
    }
     


@app.get("/search")
def search_assessment(q: str):
    return search(q)