# rag_groq_bot.py
import os
import json
import uuid
from tqdm import tqdm
from dotenv import load_dotenv
from chromadb import Client
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from groq import Groq

# === Load environment variables from .env if available ===
load_dotenv()

DATASET_PATH = "data/test.jsonl"
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "k12_content"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-20b"  # you can switch to another Groq model like "mixtral-8x7b-32768"

if not GROQ_API_KEY:
    raise ValueError("❌ Missing GROQ_API_KEY. Please set it in a .env file or environment variable.")

# === Load dataset ===
with open(DATASET_PATH, "r", encoding="utf-8") as f:
    data = [json.loads(line) for line in f]

print(f"Total QA pairs found: {len(data)}")

# === Initialize ChromaDB ===
chroma = Client(Settings())

try:
    collection = chroma.get_collection(name=COLLECTION_NAME)
    print(f"Collection '{COLLECTION_NAME}' loaded from disk!")
except Exception:
    print(f"Collection '{COLLECTION_NAME}' not found. Creating and populating...")
    collection = chroma.create_collection(name=COLLECTION_NAME)
    embed_model = SentenceTransformer(EMBED_MODEL_NAME)

    for entry in tqdm(data, desc="Adding QA pairs to ChromaDB"):
        text = entry["question"] + " " + entry["answer"]
        embedding = embed_model.encode(text).tolist()
        collection.add(
            ids=[str(uuid.uuid4())],
            documents=[text],
            embeddings=[embedding],
            metadatas=[{"question": entry["question"]}]
        )
    print(f"Chroma collection '{COLLECTION_NAME}' created and populated!")

# === Initialize Groq client ===
client = Groq(api_key=GROQ_API_KEY)
embed_model = SentenceTransformer(EMBED_MODEL_NAME)

# === Grade-level hints ===
def get_hint_text(grade_level: str) -> str:
    if grade_level in ["1", "2"]:
        return "Provide very simple hints with easy step-by-step explanation. Use small numbers and simple words."
    elif grade_level in ["3", "4", "5"]:
        return "Provide intermediate reasoning with clear steps, suitable for upper elementary students."
    else:
        return "Provide detailed multi-step reasoning suitable for middle school or higher, using equations and formal math reasoning."

# === RAG Query Function ===
def ask_groq(question, grade_level="3"):
    try:
        query_embed = embed_model.encode(question).tolist()
        results = collection.query(query_embeddings=[query_embed], n_results=3)

        if results and "documents" in results and results["documents"][0]:
            context = " ".join(results["documents"][0])
        else:
            context = "No additional context available."

        hint_text = get_hint_text(grade_level)

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": f"You are a helpful K-12 tutor. {hint_text}"},
                {"role": "user", "content": question + "\n\nContext: " + context}
            ],
            max_tokens=400
        )

        if hasattr(response, "choices") and len(response.choices) > 0:
            return response.choices[0].message.content
        else:
            return "Sorry, I couldn't generate an answer."

    except Exception as e:
        return f"Error occurred: {e}"

# === Interactive Bot Loop ===
print("\n=== K-12 RAG Tutor (with grade-level hints + .env support) ===")
print("Type 'exit' or 'quit' to stop.\n")
while True:
    q = input("Ask a question: ")
    if q.lower() in ["exit", "quit"]:
        break
    grade = input("Enter grade level (1–8): ").strip()
    answer = ask_groq(q, grade)
    print("\nAnswer:", answer, "\n")