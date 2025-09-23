# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rag_groq_bot import ask_groq  # import your RAG function

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # replace with frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "API is running"}

@app.post("/ask")
def ask_question(payload: dict):
    question = payload.get("question")
    grade = payload.get("grade")
    if not question:
        return {"error": "Question is required"}
    try:
        grade = int(grade)  # ensure grade is int
    except:
        grade = 5
    answer = ask_groq(question, grade)
    return {"answer": answer}