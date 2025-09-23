# rag_groq_bot.py
import json
import uuid
from tqdm import tqdm
from chromadb import Client
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from groq import Groq

# === Configuration ===
DATASET_PATH = "data/test.jsonl"
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "k12_content"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
GROQ_API_KEY = ""  # replace with your Groq API key
GROQ_MODEL = "openai/gpt-oss-20b"

# === Load dataset ===
with open(DATASET_PATH, "r", encoding="utf-8") as f:
    data = [json.loads(line) for line in f]

print(f"Total QA pairs found: {len(data)}")

# === Initialize ChromaDB (new client API) ===
chroma = Client(Settings())

# Check if collection exists, otherwise create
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

# === RAG Query Function ===
def ask_groq(question):
    try:
        # Retrieve top-3 relevant docs
        query_embed = embed_model.encode(question).tolist()
        results = collection.query(query_embeddings=[query_embed], n_results=3)
        
        # Combine documents; fallback if empty
        if results and "documents" in results and results["documents"][0]:
            context = " ".join(results["documents"][0])
        else:
            context = "No additional context available."

        # Ask Groq
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful K-12 tutor."},
                {"role": "user", "content": question + "\n\nContext: " + context}
            ],
            max_tokens=400
        )
        
        # Return the model’s answer
        if hasattr(response, "choices") and len(response.choices) > 0:
            return response.choices[0].message.content
        else:
            return "Sorry, I couldn't generate an answer."
    
    except Exception as e:
        return f"Error occurred: {e}"

# === Interactive Bot Loop ===
print("\n=== K-12 RAG Tutor ===")
print("Type 'exit' or 'quit' to stop.\n")
while True:
    q = input("Ask a question: ")
    if q.lower() in ["exit", "quit"]:
        break
    answer = ask_groq(q)
    print("\nAnswer:", answer, "\n")