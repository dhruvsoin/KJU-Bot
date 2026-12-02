import faiss
import re
import numpy as np
import pandas as pd
import streamlit as st
from groq import Groq
from sentence_transformers import SentenceTransformer
import os
from pathlib import Path
from dotenv import load_dotenv
from streamlit_extras.add_vertical_space import add_vertical_space

# Data paths (resolved relative to this file so the app runs from any working directory).
# The FAISS index is built by embeddings.py from chunks.csv, one vector per CSV row,
# so row i of chunks.csv is the text for vector i.
BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "college_bot" / "vector_store" / "index.faiss"
CHUNKS_PATH = BASE_DIR / "college_bot" / "dataset" / "chunks.csv"

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
# llama-3.3-70b-versatile was retired by Groq; override with GROQ_MODEL in .env if needed
groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Page configuration
st.set_page_config(
    page_title="KJU ChatBot - Kristu Jayanti University",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Hide Streamlit default elements
hide_streamlit_style = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.stDeployButton {visibility: hidden;}
</style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

if not api_key:
    st.error("🚨 GROQ_API_KEY not found! Set it in a .env file or environment variable.")
    st.stop()

# Initialize components
@st.cache_resource
def initialize_components():
    """Initialize and cache heavy components"""
    missing = [str(p) for p in (INDEX_PATH, CHUNKS_PATH) if not p.exists()]
    if missing:
        st.error(
            "❌ Required data files not found:\n\n"
            + "\n".join(f"- `{p}`" for p in missing)
            + "\n\nRun `structuring.py` and then `embeddings.py` to build them."
        )
        st.stop()

    try:
        client = Groq(api_key=api_key)
        faiss_index = faiss.read_index(str(INDEX_PATH))

        # Same column and NaN handling as embeddings.py, so positions line up with the index
        chunks = pd.read_csv(CHUNKS_PATH)["chunk_text"].fillna("").astype(str).tolist()

        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    except Exception as e:
        st.error(f"❌ Error initializing components: {str(e)}")
        import traceback
        st.error(f"Full traceback: {traceback.format_exc()}")
        st.stop()

    if faiss_index.ntotal != len(chunks):
        st.error(
            f"❌ The FAISS index has {faiss_index.ntotal} vectors but chunks.csv has {len(chunks)} rows. "
            "Re-run `embeddings.py` to rebuild the index from the current chunks."
        )
        st.stop()

    return client, faiss_index, chunks, model

client, faiss_index, chunks, model = initialize_components()

# Header Section - Clean and Professional
st.markdown("""
<div style="text-align: center; padding: 2rem 0 1rem 0;">
    <h1 style="color: #1f2937; margin-bottom: 0.5rem; font-weight: 600;">
        🎓 KJU ChatBot
    </h1>
    <p style="color: #6b7280; font-size: 1.1rem; margin: 0;">
        Your AI Assistant for Kristu Jayanti University
    </p>
</div>
""", unsafe_allow_html=True)

# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Function to generate sentence embeddings
@st.cache_data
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
    max_chars = 4000
    combined_text = "\n\n".join(retrieved_chunks)[:max_chars]
    
    prompt = f"""
    You are a professional and authoritative chatbot for Kristu Jayanti University (KJU), Bengaluru.
    The institution was formerly Kristu Jayanti College, Autonomous, and has since become a university.
    The retrieved data may still use the old name "Kristu Jayanti College"; always refer to it as
    Kristu Jayanti University in your answers.
    Your responses should be direct, informative, and strictly based on the retrieved data.  
    Use emojis sparingly and appropriately. Format your answers clearly with bullet points where needed.
    Be helpful, accurate, and maintain a professional tone throughout.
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

# Exit phrases only end the chat when they are the whole message,
# so "thank you, but what about fees?" still gets answered.
EXIT_PHRASES = {
    "exit", "quit", "bye", "bye bye", "goodbye", "good bye",
    "thank you", "thankyou", "thanks", "thank you bye", "thanks bye", "ok bye", "okay bye",
}

GOODBYE_MESSAGE = """Thank you for using KJU ChatBot!

For more information, you can contact us at:
- 📧 **Email:** info@kristujayanti.com
- 🌐 **Website:** www.kristujayanti.com
- 📞 **Phone:** +91 80 2846 0154

Have a great day! 😊"""

def is_exit_message(text):
    normalized = re.sub(r"[^a-z ]+", " ", text.lower())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized in EXIT_PHRASES

# Chat input (Streamlit pins it to the bottom of the page wherever it is called)
user_input = st.chat_input("Ask me anything about Kristu Jayanti University...")

# Welcome message (only before the first question)
if not st.session_state.messages and not user_input:
    st.markdown("""
    <div style="background-color: #f8fafc; padding: 2rem; border-radius: 8px; margin: 2rem 0; border-left: 4px solid #3b82f6;">
        <h3 style="color: #1f2937; margin-bottom: 1rem;">👋 Welcome to KJU ChatBot!</h3>
        <p style="color: #4b5563; margin-bottom: 1.5rem;">
            I'm here to help you with information about Kristu Jayanti University. 
            You can ask me about academics, admissions, campus facilities, placements, and more.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Chat messages display. st.chat_message + st.markdown renders the model's Markdown
# (bullets, bold, links) and does not interpret raw HTML in user or model text.
AVATARS = {"user": "🧑‍🎓", "assistant": "🤖"}

if st.session_state.messages or user_input:
    st.markdown("---")

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["content"])

# Handle a new question: show it, then answer it in place (no rerun needed)
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        if is_exit_message(user_input):
            bot_response = GOODBYE_MESSAGE
        else:
            with st.spinner("Thinking..."):
                try:
                    bot_response = generate_response(user_input)
                except Exception as e:
                    bot_response = f"I apologize, but I encountered an error while processing your request. Please try again or contact support if the issue persists.\n\nError details: {str(e)}"
        st.markdown(bot_response)
    st.session_state.messages.append({"role": "assistant", "content": bot_response})

# Footer
add_vertical_space(3)
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; font-size: 0.9rem; padding: 1rem 0;">
    <p>🎓 <strong>KJU ChatBot</strong> - Powered by AI | Built for Kristu Jayanti University</p>
    <p>For technical support or feedback, contact: <a href="mailto:info@kristujayanti.com">info@kristujayanti.com</a></p>
</div>
""", unsafe_allow_html=True)

# Status indicator in the corner
st.markdown("""
<div style="position: fixed; top: 20px; right: 20px; background-color: #10b981; color: white; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.8rem; z-index: 999; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
    🟢 Online
</div>
""", unsafe_allow_html=True)

# Quick help tooltip
if st.session_state.messages:
    with st.expander("ℹ Need Help?", expanded=False):
        st.markdown("""
        *Tips for better results:*
        - Be specific in your questions
        - Ask about admissions, courses, facilities, placements, etc.
        - You can ask follow-up questions for more details
        
        *Contact Information:*
        - *Email:* info@kristujayanti.com
        - *Phone:* +91 80 2846 0154
        - *Address:* K. Narayanapura, Kothanur (P.O.), Bengaluru - 560 077
        
        *Common Topics:*
        - Academic programs and curriculum
        - Admission procedures and eligibility  
        - Campus facilities and infrastructure
        - Fee structure and payment options
        - Scholarship opportunities
        - Placement records and career services
        - Hostel and accommodation facilities
        - Student activities and clubs
        """)

# Clear conversation button
if st.session_state.messages:
    add_vertical_space(2)
    if st.button("🗑 Clear Conversation", help="Start a new conversation"):
        st.session_state.messages = []
        st.rerun()