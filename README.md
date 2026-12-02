# 🎓 KJU-BOT 🤖✨  

Hey there! 👋 Welcome to **KJU-BOT**, a lil AI-powered buddy I built for **Kristu Jayanti University (KJU)**.  
Right now, it knows:  
- 🌟 Some **basic university info** (admissions, policies, etc.)  
- 💻 Stuff about **my department → Computer Science UG** 🖤  

It’s still learning, but the idea is simple: ask it something about KJU, and it’ll try its best to answer you using **RAG (Retrieval-Augmented Generation)** magic ✨.  

> 🏛️ **Heads up:** I built this back when KJU was still **Kristu Jayanti College, Autonomous**. It’s a **university** now 🎉, so the bot calls it Kristu Jayanti University — but the scraped data still uses the old college name in places.

---

## 🚀 What It Does  
- ✅ Answers about **KJU** (currently limited to CS UG + general info).  
- ✅ Uses **FAISS + embeddings** for *super-fast searching*.  
- ✅ Powered by **Groq** (default model: `openai/gpt-oss-120b`, set `GROQ_MODEL` in `.env` to change it) 💨 for smooth, human-like replies.  
- ✅ Cute lil **Streamlit chat app** as the front-end (because who doesn’t love buttons and boxes).  

---

## 🏗 How I Built It  

1️⃣ **Data Collection** 🗂️  
- Scraped info from KJU’s official website.  
- Focused on CS UG (my dept 🥹) + some general university details.  
- Cleaned it up and split it into chunks (`college_bot/dataset/chunks.csv`).  

2️⃣ **Embeddings + Vector DB** 📈  
- Used `sentence-transformers/all-MiniLM-L6-v2` to turn text into vectors.  
- Stored them inside a **FAISS database** → so the bot can *remember stuff*.  

3️⃣ **RAG Pipeline** 🧠  
- User question → embedding.  
- FAISS finds the 3 closest (distinct) chunks.  
- Query + context → **Groq LLM**.  
- Answer comes out nice & clean ✨.  

4️⃣ **UI** 💬  
- Built with **Streamlit**.  
- Simple, cute interface where you can type your doubts & get instant answers.  

---

## ▶️ Run It Yourself  

The data files are not in the repo (they’re big!), so you build them once:  

```bash
pip install -r requirements.txt

# .env
GROQ_API_KEY=your_key_here
# GROQ_MODEL=openai/gpt-oss-120b   # optional, this is the default

python website_links.py    # 1. find pages on the site  → internal_links.txt
python links_scraping.py   # 2. scrape them             → raw_data.txt
python structuring.py      # 3. clean + chunk           → college_bot/dataset/chunks.csv
python embeddings.py       # 4. embed + index           → college_bot/vector_store/index.faiss

streamlit run App.py       # chat in the browser 💬
python Basic_UI.py         # or chat in the terminal
```

👉 If you change the data, re-run `structuring.py` **and** `embeddings.py` so the index and chunks stay in sync (the app checks this and tells you if they don’t match).  

---

## 📸 Screenshots  

Here’s how the bot looks in action:  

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

Known data quirks 🧹: the scraped text repeats a lot (many chunks are duplicates) and some chunks are just short headings, so the bot sometimes can’t find an answer that *is* on the website. Cleaning that up is on the list!  

---

## 🛠 Tech Stack (aka my toolbox 🧰)  
- **Python** 🐍  
- **FAISS** for vector search  
- **Sentence Transformers (all-MiniLM-L6-v2)** for embeddings  
- **Groq** (`openai/gpt-oss-120b` by default) for text generation ⚡  
- **Streamlit** for the front-end 💻  

---

## 🤝 Wanna Contribute?  
Feel free to:  
- 🐞 Report bugs → open an **issue**  
- 💡 Suggest cool features → send a **pull request**  

Or just say hi 👋 → **info.dhruvsoin@gmail.com**  

---

✨ *KJU-BOT is small now, but one day it’ll know everything about KJU 🏫💖*  
