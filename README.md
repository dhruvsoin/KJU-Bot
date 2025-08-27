# 🎓 KJU-BOT 🤖✨  

Hey there! 👋 Welcome to **KJU-BOT**, a lil AI-powered buddy I built for **Kristu Jayanti University (KJU)**.  
Right now, it knows:  
- 🌟 Some **basic university info** (admissions, policies, etc.)  
- 💻 Stuff about **my department → Computer Science UG** 🖤  

It’s still learning, but the idea is simple: ask it something about KJU, and it’ll try its best to answer you using **RAG (Retrieval-Augmented Generation)** magic ✨.  

---

## 🚀 What It Does  
- ✅ Answers about **KJU** (currently limited to CS UG + general info).  
- ✅ Uses **FAISS + embeddings** for *super-fast searching*.  
- ✅ Powered by **Groq’s Llama-3.3-70B model** 🦙💨 for smooth, human-like replies.  
- ✅ Cute lil **Streamlit chat app** as the front-end (because who doesn’t love buttons and boxes).  

---

## 🏗 How I Built It  

1️⃣ **Data Collection** 🗂️  
- Scraped info from KJU’s official website.  
- Focused on CS UG (my dept 🥹) + some general university details.  
- Saved it into a structured JSON file.  

2️⃣ **Embeddings + Vector DB** 📈  
- Used `sentence-transformers/all-MiniLM-L6-v2` to turn text into vectors.  
- Stored them inside a **FAISS database** → so the bot can *remember stuff*.  

3️⃣ **RAG Pipeline** 🧠  
- User question → embedding.  
- FAISS finds the closest match.  
- Query + context → **Groq Llama-3.3-70B**.  
- Answer comes out nice & clean ✨.  

4️⃣ **UI** 💬  
- Built with **Streamlit**.  
- Simple, cute interface where you can type your doubts & get instant answers.  

---

## 📸 Screenshots  

Here’s how the bot looks in action:  

👉 *Replace these placeholders with your actual screenshots later!*  

![Screenshot 1](Chatbot001.png)  
![Screenshot 2](Chatbot01.png)  
![Screenshot 3](Chatbot02.png)  
![Screenshot 3](Chatbot03.png) 

---

## 🌸 Future Plans (aka To-Do list)  
- 📚 Add info about *all departments* (not just CS).  
- 🎨 Make the UI prettier & more interactive.  
- 💬 Teach the bot to *remember chat history*.  
- 🌍 Add **multilingual support** so everyone can use it.  

---

## ⚠️ Data Right Now  
Currently, the dataset =  
- Basic KJU info ✨  
- Computer Science UG dept only 💻  

👉 I’ll expand it later to cover more programs, facilities, and events. (baby steps 🐣)  

---

## 🛠 Tech Stack (aka my toolbox 🧰)  
- **Python** 🐍  
- **FAISS** for vector search  
- **Sentence Transformers (all-MiniLM-L6-v2)** for embeddings  
- **Groq Llama-3.3-70B** for text generation 🦙⚡  
- **Streamlit** for the front-end 💻  

---

## 🤝 Wanna Contribute?  
Feel free to:  
- 🐞 Report bugs → open an **issue**  
- 💡 Suggest cool features → send a **pull request**  

Or just say hi 👋 → **info.dhruvsoin@gmail.com**  

---

✨ *KJU-BOT is small now, but one day it’ll know everything about KJU 🏫💖*  
