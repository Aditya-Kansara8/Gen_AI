# backend/main.py
from typing import List, Dict, Any

import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag_groq_bot import ask_groq            # RAG tutor answer
from quiz_gen import generate_quiz_items     # Quiz generator (new module)


app = FastAPI(title="K-12 RAG Tutor API")

# === CORS (allow your React dev server; tighten in prod) ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # e.g. ["http://localhost:3000"] in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === LaTeX formatter for frontend KaTeX ===
def format_latex(answer: str) -> str:
    """
    Convert Groq-style LaTeX delimiters into KaTeX-friendly ones:
      \[...\]  -> $$...$$  (block)
      \(...\)  -> $...$    (inline)
      Standalone math expressions -> $...$ (inline)
    """
    if not answer:
        return answer
    
    # Block math
    answer = re.sub(r"\\\[([\s\S]*?)\\\]", r"$$\1$$", answer)
    # Inline math
    answer = re.sub(r"\\\(([\s\S]*?)\\\)", r"$\1$", answer)
    
    # Handle standalone math expressions (like -\frac{8}{7}, \sqrt{2}, etc.)
    # Look for patterns that start with \ and contain math symbols
    math_patterns = [
        r'\\frac\{[^}]+\}\{[^}]+\}',  # fractions
        r'\\sqrt\{[^}]+\}',           # square roots
        r'\\[a-zA-Z]+\{[^}]*\}',      # other LaTeX commands
        r'\\[a-zA-Z]+',               # simple LaTeX commands
    ]
    
    for pattern in math_patterns:
        # Find standalone math expressions not already wrapped in $ or $$
        answer = re.sub(
            r'(?<!\$)(?<!\$\$)\\frac\{[^}]+\}\{[^}]+\}(?!\$)', 
            r'$\g<0>$', 
            answer
        )
        answer = re.sub(
            r'(?<!\$)(?<!\$\$)\\sqrt\{[^}]+\}(?!\$)', 
            r'$\g<0>$', 
            answer
        )
        answer = re.sub(
            r'(?<!\$)(?<!\$\$)\\[a-zA-Z]+\{[^}]*\}(?!\$)', 
            r'$\g<0>$', 
            answer
        )
        answer = re.sub(
            r'(?<!\$)(?<!\$\$)\\[a-zA-Z]+(?!\$)', 
            r'$\g<0>$', 
            answer
        )
    
    return answer


# === Health check ===
@app.get("/")
def health():
    return {"status": "API is running"}


# === Payload models ===
class AskPayload(BaseModel):
    question: str
    grade: int


class QuizGenPayload(BaseModel):
    topic: str
    grade: int
    num_questions: int = 5
    difficulty: str = "medium"


class QuizAnswer(BaseModel):
    id: str            # question id
    selected: str      # "A"/"B"/"C"/"D"


class QuizGradePayload(BaseModel):
    # Original items returned by /quiz/generate (they include 'correct' & 'explanation_md')
    items: List[Dict[str, Any]]
    # User selections
    answers: List[QuizAnswer]


# === Tutor endpoint ===
@app.post("/ask")
async def ask_question(payload: AskPayload):
    raw_answer = ask_groq(payload.question, payload.grade)
    return {"answer": format_latex(raw_answer)}


# === Quiz generation endpoint ===
@app.post("/quiz/generate")
async def quiz_generate(payload: QuizGenPayload):
    try:
        data = generate_quiz_items(
            topic=payload.topic,
            grade=payload.grade,
            n=payload.num_questions,
            difficulty=payload.difficulty,
        )
        # Normalize LaTeX so the frontend renders nicely
        for it in data.get("items", []):
            it["question_md"] = format_latex(it.get("question_md", ""))
            it["explanation_md"] = format_latex(it.get("explanation_md", ""))
        return data
    except Exception as e:
        # Never 500 to the browser; return a graceful payload
        return {
            "items": [],
            "meta": {
                "topic": payload.topic,
                "grade": payload.grade,
                "difficulty": payload.difficulty,
            },
            "error": f"Quiz generation failed: {e}",
        }


# === Quiz grading endpoint ===
@app.post("/quiz/grade")
async def quiz_grade(payload: QuizGradePayload):
    try:
        # Calculate score
        correct = 0
        total = len(payload.answers)
        results = []
        
        for answer in payload.answers:
            # Find the corresponding item
            item = next((item for item in payload.items if item["id"] == answer.id), None)
            if not item:
                continue
                
            is_correct = answer.selected == item["correct"]
            if is_correct:
                correct += 1
                
            results.append({
                "id": answer.id,
                "is_correct": is_correct,
                "selected": answer.selected,
                "correct": item["correct"],
                "explanation_md": item.get("explanation_md", "")
            })
        
        return {
            "score": correct,
            "total": total,
            "results": results
        }
    except Exception as e:
        return {
            "score": 0,
            "total": 0,
            "results": [],
            "error": f"Quiz grading failed: {e}"
        }
