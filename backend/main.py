# main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from rag_groq_bot import ask_groq
import re

app = FastAPI()

# === CORS Middleware (frontend-backend connection) ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow frontend (React dev server)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def format_latex(answer: str) -> str:
    """
    Convert LaTeX delimiters from Groq (\\[...\\], \\(...\\)) 
    into $$...$$ (block math) and $...$ (inline math) 
    so KaTeX in frontend can render correctly.
    """
    if not answer:
        return answer

    # Convert block math: \[ ... \] → $$ ... $$
    answer = re.sub(r"\\\[([\s\S]*?)\\\]", r"$$\1$$", answer)

    # Convert inline math: \( ... \) → $ ... $
    answer = re.sub(r"\\\(([\s\S]*?)\\\)", r"$\1$", answer)

    return answer

@app.post("/ask")
async def ask_question(request: Request):
    data = await request.json()
    question = data.get("question", "")
    grade = data.get("grade", 5)

    if not question:
        return {"answer": "❌ Please provide a question."}

    # Call RAG + Groq without character limit
    raw_answer = ask_groq(question, grade)

    # Post-process LaTeX formatting
    formatted_answer = format_latex(raw_answer)

    return {"answer": formatted_answer}