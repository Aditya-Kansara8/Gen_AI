import os
import pandas as pd
from groq import Groq

# Load API key
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("❌ GROQ_API_KEY not found. Please export it before running.")

client = Groq(api_key=api_key)

# Example dataset (CSV with columns: question, expected_answer)
DATA_FILE = "data/prompts.csv"

def ask_groq(question: str, system_prompt: str = "You are a helpful assistant."):
    """Send a question to Groq API and return the response."""
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",   # ✅ using requested model
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            max_tokens=200,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Error: {e}"

def evaluate():
    df = pd.read_csv(DATA_FILE)
    outputs = []

    for _, row in df.iterrows():
        q = row["question"]
        expected = row.get("expected_answer", "")
        answer = ask_groq(q)

        outputs.append({
            "question": q,
            "expected_answer": expected,
            "groq_answer": answer
        })

        print(f"\nQ: {q}\nExpected: {expected}\nGroq: {answer}\n{'-'*50}")

    # Save results
    result_df = pd.DataFrame(outputs)
    result_df.to_csv("results.csv", index=False)
    print("\n✅ Results saved to results.csv")

if __name__ == "__main__":
    evaluate()