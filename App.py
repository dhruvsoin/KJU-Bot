import faiss
import json
import numpy as np
import streamlit as st
from groq import Groq
from sentence_transformers import SentenceTransformer
import os
from dotenv import load_dotenv
import time
from streamlit_extras.add_vertical_space import add_vertical_space
from streamlit_extras.colored_header import colored_header
from datetime import datetime

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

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
    try:
        client = Groq(api_key=api_key)
        faiss_index = faiss.read_index("college_bot/vector_store/index.faiss")
        
        with open("college_bot/structured/raw_data.json", "r", encoding="utf-8") as f:
            structured_data = json.load(f)
        
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        
        return client, faiss_index, structured_data, model
    except Exception as e:
        st.error(f"❌ Error initializing components: {str(e)}")
        import traceback
        st.error(f"Full traceback: {traceback.format_exc()}")
        st.stop()

client, faiss_index, structured_data, model = initialize_components()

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
    """Convert query to embedding and search FAISS index."""
    query_vector = np.array(get_embedding(query_text)).reshape(1, -1)
    _, indices = faiss_index.search(query_vector, k)
    return [structured_data[i] for i in indices[0] if 0 <= i < len(structured_data)]

# Response generation with structured prompts
def generate_response(question):
    """Retrieve relevant text and generate response using Groq."""
    retrieved_chunks = search_faiss(question)
    max_tokens = 4000
    combined_text = " ".join([chunk['content'] for chunk in retrieved_chunks])[:max_tokens]
    
    prompt = f"""
    You are a professional and authoritative chatbot for Kristu Jayanti College, Autonomous (Bengaluru).  
    Your responses should be direct, informative, and strictly based on the retrieved data.  
    Use emojis sparingly and appropriately. Format your answers clearly with bullet points where needed.
    Be helpful, accurate, and maintain a professional tone throughout.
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

# Welcome message and suggestions (only show when no messages)
if not st.session_state.messages:
    st.markdown("""
    <div style="background-color: #f8fafc; padding: 2rem; border-radius: 8px; margin: 2rem 0; border-left: 4px solid #3b82f6;">
        <h3 style="color: #1f2937; margin-bottom: 1rem;">👋 Welcome to KJU ChatBot!</h3>
        <p style="color: #4b5563; margin-bottom: 1.5rem;">
            I'm here to help you with information about Kristu Jayanti University. 
            You can ask me about academics, admissions, campus facilities, placements, and more.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Chat messages display - ChatGPT style
if st.session_state.messages:
    st.markdown("---")
    
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            # User message - right aligned
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-end; margin: 1rem 0;">
                <div style="background-color: #3b82f6; color: white; padding: 1rem 1.5rem; border-radius: 18px; max-width: 70%; word-wrap: break-word;">
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        else:
            # Assistant message - left aligned
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-start; margin: 1rem 0;">
                <div style="background-color: #f1f5f9; color: #1f2937; padding: 1rem 1.5rem; border-radius: 18px; max-width: 85%; word-wrap: break-word; border: 1px solid #e2e8f0;">
                    <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                        <span style="background-color: #3b82f6; color: white; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; font-size: 12px; margin-right: 0.5rem;">🤖</span>
                        <strong style="color: #3b82f6;">KJU Assistant</strong>
                    </div>
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Ask me anything about Kristu Jayanti University...")

if user_input:
    # Add user message to session state
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Check for exit keywords
    exit_keywords = ["exit", "bye", "thank you", "thankyou", "goodbye"]
    if any(keyword in user_input.lower() for keyword in exit_keywords):
        bot_response = """Thank you for using KJU ChatBot! 

For more information, you can contact us at:
📧 *Email:* info@kristujayanti.com
🌐 *Website:* www.kristujayanti.com
📞 *Phone:* +91 80 2846 0154

Have a great day! 😊"""
        
        st.session_state.messages.append({"role": "assistant", "content": bot_response})
        st.rerun()
    
    else:
        # Generate response
        with st.spinner("Thinking..."):
            try:
                bot_response = generate_response(user_input)
                st.session_state.messages.append({"role": "assistant", "content": bot_response})
            except Exception as e:
                error_response = f"I apologize, but I encountered an error while processing your request. Please try again or contact support if the issue persists.\n\nError details: {str(e)}"
                st.session_state.messages.append({"role": "assistant", "content": error_response})
        
        st.rerun()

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

# Error handling for missing files
try:
    # Test if required files exist
    if not os.path.exists("college_bot/vector_store/index.faiss"):
        st.error("❌ FAISS index file not found. Please ensure 'college_bot/vector_store/index.faiss' exists.")
    
    if not os.path.exists("college_bot/structured/raw_data.json"):
        st.error("❌ Data file not found. Please ensure 'college_bot/structured/raw_data.json' exists.")
        
except Exception as e:
    st.error(f"❌ System error: {str(e)}")