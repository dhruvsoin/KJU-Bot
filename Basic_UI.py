import faiss
import json
import numpy as np
from groq import Groq
from sentence_transformers import SentenceTransformer
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("❌ GROQ_API_KEY not found! Set it in a .env file or environment variable.")
    exit()

# Initialize Groq API
client = Groq(api_key=api_key)

# Load FAISS index
faiss_index = faiss.read_index("vector_store/index.faiss")

# Load structured data
with open("college_bot/structured/raw_data.json", "r", encoding="utf-8") as f:
    structured_data = json.load(f)

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Function to generate sentence embeddings
def get_embedding(text):
    """Generate sentence embedding using MiniLM."""
    return model.encode([text], convert_to_numpy=True)[0]

# FAISS Search
def search_faiss(query_text, k=3):
    """Convert query to embedding and search FAISS index."""
    query_vector = np.array(get_embedding(query_text)).reshape(1, -1)
    _, indices = faiss_index.search(query_vector, k)
    return [structured_data[i] for i in indices[0] if 0 <= i < len(structured_data)]

# Response generation with structured prompts
def generate_response(question):
    """Retrieve relevant text and generate response using Groq."""
    retrieved_chunks = search_faiss(question)
    max_tokens = 4000  # Safety limit
    combined_text = " ".join([chunk['content'] for chunk in retrieved_chunks])[:max_tokens]

    prompt = """
        You are a professional and authoritative chatbot for Kristu Jayanti College, Autonomous (Bengaluru).  
        Your responses should be direct, informative, and strictly based on the retrieved data.  
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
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
