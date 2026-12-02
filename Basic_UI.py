import faiss
import numpy as np
import pandas as pd
from groq import Groq
from sentence_transformers import SentenceTransformer
import os
from pathlib import Path
from dotenv import load_dotenv

# Data paths (same as App.py). Row i of chunks.csv is the text for FAISS vector i.
BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "college_bot" / "vector_store" / "index.faiss"
CHUNKS_PATH = BASE_DIR / "college_bot" / "dataset" / "chunks.csv"

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
# llama-3.3-70b-versatile was retired by Groq; override with GROQ_MODEL in .env if needed
groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
if not api_key:
    print("❌ GROQ_API_KEY not found! Set it in a .env file or environment variable.")
    exit()

# Initialize Groq API
client = Groq(api_key=api_key)

# Load FAISS index and the chunk texts it was built from
for path in (INDEX_PATH, CHUNKS_PATH):
    if not path.exists():
        print(f"❌ {path} not found. Run structuring.py and then embeddings.py to build it.")
        exit()

faiss_index = faiss.read_index(str(INDEX_PATH))
chunks = pd.read_csv(CHUNKS_PATH)["chunk_text"].fillna("").astype(str).tolist()

if faiss_index.ntotal != len(chunks):
    print(f"❌ FAISS index has {faiss_index.ntotal} vectors but chunks.csv has {len(chunks)} rows. Re-run embeddings.py.")
    exit()

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Function to generate sentence embeddings
def get_embedding(text):
    """Generate sentence embedding using MiniLM."""
    return model.encode([text], convert_to_numpy=True)[0]

# FAISS Search
def search_faiss(query_text, k=3):
    """Return the k closest distinct chunks for the query.

    The scraped pages repeat shared site content, so chunks.csv has many identical
    chunks. Fetch extra candidates and drop duplicates so the k slots hold k different passages.
    """
    query_vector = np.array(get_embedding(query_text)).reshape(1, -1)
    _, indices = faiss_index.search(query_vector, k * 10)
    results = []
    for i in indices[0]:
        if 0 <= i < len(chunks) and chunks[i].strip() and chunks[i] not in results:
            results.append(chunks[i])
            if len(results) == k:
                break
    return results

# Response generation with structured prompts
def generate_response(question):
    """Retrieve relevant text and generate response using Groq."""
    retrieved_chunks = search_faiss(question)
    max_chars = 4000  # Safety limit
    combined_text = "\n\n".join(retrieved_chunks)[:max_chars]

    prompt = """
        You are a professional and authoritative chatbot for Kristu Jayanti University (KJU), Bengaluru.
        The institution was formerly Kristu Jayanti College, Autonomous, and has since become a university.
        The retrieved data may still use the old name "Kristu Jayanti College"; always refer to it as
        Kristu Jayanti University in your answers.
        Your responses should be direct, informative, and strictly based on the retrieved data.  
    """

    response = client.chat.completions.create(
        model=groq_model,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "system", "content": combined_text},
            {"role": "user", "content": question},
        ],
        temperature=0.5,
        top_p=1,
        stream=False,
    )
    return response.choices[0].message.content

# Main CLI loop
def main():
    print("🎓 KJU-Chatbot - Ask me about Kristu Jayanti University!")
    print("Type 'exit' or 'bye' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue

        if user_input.lower() in ["exit", "bye", "thank you", "thankyou"]:
            print("🤖 Bot: Thank you for reaching out. For more queries, contact us at info@kristujayanti.com. Have a great day! 😊")
            break

        bot_response = generate_response(user_input)
        print(f"🤖 Bot: {bot_response}\n")


if __name__ == "__main__":
    main()
