# Antimatter-AI
# ⚛️ Antimatter AI

Antimatter AI is a **local-first AI assistant** built with **Streamlit** and **Ollama**.  
It is designed for experimentation, creativity, and thoughtful interaction — with a strong focus on **privacy**, **user control**, and **transparency**.

All chat data is stored **locally on your own computer**.

---

## ✨ Features

- 🧠 **Local chat memory** using SQLite  
- 💬 **Multiple chat sessions** with titles  
- 🧹 **Clear chat history** button  
- 🗑️ **Delete chats** using the bin icon  
- 🎭 **Multiple personalities** (Friendly, Coder, Tutor, Creative, Temporal, etc.)
- 🧭 **Truth Meter** to highlight confidence and uncertainty in responses
- 📎 **File upload & text extraction** (PDF, DOCX, TXT, code files)
- 🎙️ **Voice input (Speech-to-Text)**  
- 🔊 **Text-to-Speech (TTS)**  
- 🎨 **Optional image generation**
- ⚡ Runs on **local LLMs via Ollama**

---

## 🧭 Truth Meter

Antimatter AI includes a **Truth Meter** designed to promote **critical thinking** and responsible AI use.

The Truth Meter:
- Highlights how **confident or uncertain** a response may be
- Helps distinguish between:
  - factual information
  - assumptions
  - opinions
  - creative or speculative answers
- Encourages users to **question and verify**, not blindly trust

### Important notes
- The Truth Meter is **not a fact-checker**
- It does **not guarantee correctness**
- It does **not replace human judgment**

Its goal is transparency — helping users understand the **limits of AI responses**.

---

 🧪 Tech Stack

- Python 3
- Streamlit
- Ollama (local large language models)
- SQLite (local database)
- Pollinations.ai (image generation only, optional)

---

🚀 Getting Started

1) Requirements
- Python **3.10+**
- Ollama is installed and running

Install Ollama from:  
https://ollama.com

---
Antimatter AI is free for personal and educational use.

If you use Antimatter AI professionally or commercially,
please consider purchasing a Pro License (£5)
to support development.

 2) Install dependencies
```bash
pip install streamlit ollama requests pypdf python-docx SpeechRecognition beautifulsoup4
For Linux:
sudo apt install portaudio19-dev
sudo apt install espeak

