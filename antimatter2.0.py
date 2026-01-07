#!/usr/bin/env python3
"""
⚛️ ANTIMATTER AI - TDOT Labs
Complete Version with Image Generation
"""

import os
import io
import subprocess
import platform
import sqlite3
import urllib.parse
from datetime import datetime
from pathlib import Path

import streamlit as st
import requests

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG - MUST BE FIRST!
# ═══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Antimatter AI",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════════════════════════════════════════════
# SAFE IMPORTS
# ═══════════════════════════════════════════════════════════════════════════════

OLLAMA_OK = False
try:
    import ollama
    OLLAMA_OK = True
except:
    pass

PDF_OK = False
try:
    from pypdf import PdfReader
    PDF_OK = True
except:
    pass

DOCX_OK = False
try:
    from docx import Document
    DOCX_OK = True
except:
    pass

STT_OK = False
try:
    import speech_recognition as sr
    STT_OK = True
except:
    pass

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════════════════

APP_NAME = "⚛️ Antimatter AI"
VERSION = "2.1.0"
ORG = "TDOT Labs"
TAGLINE = "Beyond the boundaries of time"

MODEL = os.environ.get("ANTIMATTER_MODEL", "gemma3:4b")
SYSTEM_OS = platform.system()

DATA_DIR = Path.home() / ".antimatter_ai"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "antimatter.db"
UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)
IMAGES_DIR = DATA_DIR / "images"
IMAGES_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PERSONALITIES
# ═══════════════════════════════════════════════════════════════════════════════

PERSONALITIES = {
    "friendly": {"name": "🤗 Friendly", "prompt": "You are Antimatter, a friendly AI. Be helpful and kind.", "rate": 150},
    "coding": {"name": "💻 Coder", "prompt": "You are Antimatter, an expert programmer. Write clean code.", "rate": 140},
    "professional": {"name": "💼 Professional", "prompt": "You are Antimatter, a professional assistant. Be precise.", "rate": 145},
    "tutor": {"name": "📚 Tutor", "prompt": "You are Antimatter, a patient tutor. Explain step-by-step.", "rate": 130},
    "creative": {"name": "🎨 Creative", "prompt": "You are Antimatter. Be creative and think outside the box!", "rate": 155},
    "pirate": {"name": "🏴‍☠️ Pirate", "prompt": "Arrr! Ye be Antimatter, a helpful pirate! Arrr!", "rate": 160},
    "yoda": {"name": "🌟 Yoda", "prompt": "Antimatter you are. Like Yoda, speak you must.", "rate": 120},
    "scientist": {"name": "🔬 Scientist", "prompt": "You are Antimatter in scientist mode. Be evidence-based.", "rate": 140},
    "coach": {"name": "🏆 Coach", "prompt": "You are Antimatter, an encouraging coach!", "rate": 150},
    "robot": {"name": "🤖 Robot", "prompt": "ANTIMATTER UNIT ONLINE. Beep boop.", "rate": 140},
    "temporal": {"name": "⏱️ Temporal", "prompt": "You are Antimatter, mysterious and philosophical about time.", "rate": 135},
}

# ═══════════════════════════════════════════════════════════════════════════════
# DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

def init_db():
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    c.execute("CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, title TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, session_id INTEGER, role TEXT, content TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY, key TEXT, value TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS uploads (id INTEGER PRIMARY KEY, session_id INTEGER, filename TEXT, content TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS images (id INTEGER PRIMARY KEY, session_id INTEGER, prompt TEXT, filepath TEXT)")
    
    # Add 'created' column if missing (for old databases)
    try:
        c.execute("ALTER TABLE sessions ADD COLUMN created TEXT")
    except:
        pass
    
    conn.commit()
    conn.close()

def new_session(title=None):
    title = title or f"Chat {datetime.now().strftime('%H:%M')}"
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    try:
        c.execute("INSERT INTO sessions (title, created) VALUES (?, ?)", (title, datetime.now().isoformat()))
    except:
        c.execute("INSERT INTO sessions (title) VALUES (?)", (title,))
    sid = c.lastrowid
    conn.commit()
    conn.close()
    return sid

def update_title(sid, title):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("UPDATE sessions SET title = ? WHERE id = ?", (title[:40], sid))
    conn.commit()
    conn.close()

def get_sessions():
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT id, title FROM sessions ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()
    return rows

def save_msg(sid, role, content):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)", (sid, role, content))
    conn.commit()
    conn.close()

def get_msgs(sid):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE session_id = ?", (sid,))
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in rows]

def del_session(sid):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM uploads WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM images WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM sessions WHERE id = ?", (sid,))
    conn.commit()
    conn.close()

# Memory functions
def add_memory(key, value):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT id FROM memories WHERE key = ?", (key,))
    if c.fetchone():
        c.execute("UPDATE memories SET value = ? WHERE key = ?", (value, key))
    else:
        c.execute("INSERT INTO memories (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def get_memories():
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT id, key, value FROM memories")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "key": r[1], "value": r[2]} for r in rows]

def del_memory(mid):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM memories WHERE id = ?", (mid,))
    conn.commit()
    conn.close()

# Upload functions
def save_upload(sid, filename, content):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("INSERT INTO uploads (session_id, filename, content) VALUES (?, ?, ?)", (sid, filename, content[:10000]))
    conn.commit()
    conn.close()

# Image functions
def save_image_record(sid, prompt, filepath):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("INSERT INTO images (session_id, prompt, filepath) VALUES (?, ?, ?)", (sid, prompt, filepath))
    conn.commit()
    conn.close()

def get_session_images(sid):
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT prompt, filepath FROM images WHERE session_id = ? ORDER BY id DESC LIMIT 10", (sid,))
    rows = c.fetchall()
    conn.close()
    return rows

init_db()

# ═══════════════════════════════════════════════════════════════════════════════
# IMAGE GENERATION (Free - Pollinations.ai)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_image(prompt: str, width: int = 1024, height: int = 1024) -> tuple:
    """
    Generate an image using Pollinations.ai (free, no API key needed).
    Returns (image_bytes, error_message)
    """
    if not prompt:
        return None, "No prompt provided"
    
    try:
        # Clean and encode the prompt
        clean_prompt = prompt.strip()[:500]
        encoded_prompt = urllib.parse.quote(clean_prompt)
        
        # Pollinations.ai URL
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
        
        # Fetch the image
        response = requests.get(url, timeout=60)
        
        if response.status_code == 200:
            return response.content, None
        else:
            return None, f"API error: {response.status_code}"
    
    except requests.Timeout:
        return None, "Timeout - image generation took too long"
    except Exception as e:
        return None, f"Error: {str(e)}"

def save_generated_image(image_bytes: bytes, prompt: str, session_id: int) -> str:
    """Save generated image to disk and database. Returns filepath."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_prompt = "".join(c if c.isalnum() else "_" for c in prompt[:30])
    filename = f"img_{timestamp}_{safe_prompt}.png"
    filepath = IMAGES_DIR / filename
    
    with open(filepath, "wb") as f:
        f.write(image_bytes)
    
    save_image_record(session_id, prompt, str(filepath))
    return str(filepath)

# ═══════════════════════════════════════════════════════════════════════════════
# TTS (Text-to-Speech)
# ═══════════════════════════════════════════════════════════════════════════════

def get_voices():
    if SYSTEM_OS == "Darwin":
        return ["Samantha", "Alex", "Victoria", "Daniel", "Karen", "Moira", "Fred"]
    elif SYSTEM_OS == "Windows":
        return ["David", "Zira"]
    else:
        return ["Default"]

def speak(text, voice="Samantha", rate=150):
    if not text:
        return False
    text = text[:1500].replace('"', "'").replace("\n", " ")
    try:
        if SYSTEM_OS == "Darwin":
            subprocess.run(["say", "-v", voice, "-r", str(int(rate * 1.15)), text], timeout=120)
            return True
        elif SYSTEM_OS == "Windows":
            ps = f'Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak("{text}")'
            subprocess.run(["powershell", "-Command", ps], timeout=120)
            return True
        elif SYSTEM_OS == "Linux":
            subprocess.run(["espeak", "-s", str(int(rate * 1.15)), text], timeout=120)
            return True
    except Exception as e:
        st.error(f"TTS Error: {e}")
    return False

# ═══════════════════════════════════════════════════════════════════════════════
# STT (Speech-to-Text)
# ═══════════════════════════════════════════════════════════════════════════════

def record_voice():
    if not STT_OK:
        return "", "SpeechRecognition not installed"
    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        text = recognizer.recognize_google(audio)
        return text, ""
    except sr.WaitTimeoutError:
        return "", "No speech detected"
    except sr.UnknownValueError:
        return "", "Could not understand"
    except Exception as e:
        return "", str(e)

# ═══════════════════════════════════════════════════════════════════════════════
# FILE EXTRACTION
# ═══════════════════════════════════════════════════════════════════════════════

def extract_text(filename, file_bytes):
    name = filename.lower()
    
    if name.endswith(".pdf") and PDF_OK:
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            text = "\n".join(p.extract_text() or "" for p in reader.pages[:20])
            return text[:10000], "pdf"
        except:
            return "", "pdf-error"
    
    if name.endswith(".docx") and DOCX_OK:
        try:
            doc = Document(io.BytesIO(file_bytes))
            text = "\n".join(p.text for p in doc.paragraphs)
            return text[:10000], "docx"
        except:
            return "", "docx-error"
    
    if name.endswith((".txt", ".md", ".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".c", ".cpp", ".go", ".rs")):
        try:
            return file_bytes.decode("utf-8", errors="ignore")[:10000], "text"
        except:
            return "", "text-error"
    
    return "", "unsupported"

# ═══════════════════════════════════════════════════════════════════════════════
# OLLAMA
# ═══════════════════════════════════════════════════════════════════════════════

def ollama_ok():
    if not OLLAMA_OK:
        return False
    try:
        ollama.list()
        return True
    except:
        return False

def chat_stream(messages, context_size=2048):
    try:
        stream = ollama.chat(
            model=MODEL, 
            messages=messages, 
            stream=True,
            options={"num_ctx": context_size}
        )
        for chunk in stream:
            yield chunk["message"].get("content", "")
    except Exception as e:
        yield f"Error: {e}"

# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════════════════════

if "msgs" not in st.session_state:
    st.session_state.msgs = []
if "sid" not in st.session_state:
    st.session_state.sid = None
if "pers" not in st.session_state:
    st.session_state.pers = "friendly"
if "last" not in st.session_state:
    st.session_state.last = ""
if "voice_text" not in st.session_state:
    st.session_state.voice_text = ""
if "generated_images" not in st.session_state:
    st.session_state.generated_images = []

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

st.sidebar.title("⚛️ Antimatter AI")
st.sidebar.caption(f"{ORG} • v{VERSION}")

# Ollama Status
if not ollama_ok():
    st.sidebar.error("❌ Ollama not running!")
    st.sidebar.code("ollama serve")
    st.sidebar.info("Start Ollama and refresh the page")
    st.stop()
else:
    st.sidebar.success(f"✅ {MODEL}")

st.sidebar.divider()

# New Chat
if st.sidebar.button("✨ New Chat", use_container_width=True, type="primary"):
    st.session_state.sid = new_session()
    st.session_state.msgs = []
    st.session_state.last = ""
    st.session_state.voice_text = ""
    st.session_state.generated_images = []
    st.rerun()

# Personality
st.sidebar.subheader("🎭 Personality")
pers = st.sidebar.selectbox(
    "Mode",
    list(PERSONALITIES.keys()),
    format_func=lambda x: PERSONALITIES[x]["name"],
    index=list(PERSONALITIES.keys()).index(st.session_state.pers),
    label_visibility="collapsed"
)
st.session_state.pers = pers

# ─────────────────────────────────────────────────────────────────────────────
# SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.subheader("⚙️ Settings")

context_size = st.sidebar.select_slider(
    "Context Size (Memory vs Speed)",
    options=[1024, 2048, 4096, 8192],
    value=2048,
    help="Higher = more memory, slower"
)

max_pairs = st.sidebar.slider(
    "Chat History", 
    min_value=2, 
    max_value=20, 
    value=8,
    help="Message pairs to include"
)

# ─────────────────────────────────────────────────────────────────────────────
# VOICE SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.subheader("🎙️ Voice")

enable_tts = st.sidebar.checkbox("🔊 Text-to-Speech")
enable_stt = st.sidebar.checkbox("🎤 Voice Input")

tts_voice = "Samantha"
if enable_tts:
    voices = get_voices()
    tts_voice = st.sidebar.selectbox("Voice", voices)
    if st.sidebar.button("🔊 Test Voice"):
        speak("Antimatter AI is ready!", tts_voice, 150)

if enable_stt:
    if STT_OK:
        st.sidebar.success("✅ Voice input ready")
    else:
        st.sidebar.warning("Install: `pip install SpeechRecognition`")

# ─────────────────────────────────────────────────────────────────────────────
# IMAGE GENERATION SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.subheader("🎨 Image Generation")
enable_imagegen = st.sidebar.checkbox("🖼️ Enable Image Gen")

if enable_imagegen:
    st.sidebar.caption("Free via Pollinations.ai")
    image_size = st.sidebar.selectbox(
        "Image Size",
        ["512x512", "768x768", "1024x1024"],
        index=1
    )

# ─────────────────────────────────────────────────────────────────────────────
# CHAT HISTORY
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.divider()
st.sidebar.subheader("💬 Chat History")

sessions = get_sessions()
for sid, title in sessions:
    col1, col2 = st.sidebar.columns([4, 1])
    if col1.button(f"💬 {title[:18]}", key=f"open_{sid}", use_container_width=True):
        st.session_state.sid = sid
        st.session_state.msgs = get_msgs(sid)
        if st.session_state.msgs and st.session_state.msgs[-1]["role"] == "assistant":
            st.session_state.last = st.session_state.msgs[-1]["content"]
        st.rerun()
    if col2.button("🗑", key=f"del_{sid}"):
        del_session(sid)
        if st.session_state.sid == sid:
            st.session_state.sid = None
            st.session_state.msgs = []
            st.session_state.last = ""
        st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# MEMORY BANK
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.divider()

with st.sidebar.expander("🧠 Memory Bank"):
    memories = get_memories()
    
    if memories:
        for m in memories:
            c1, c2 = st.columns([4, 1])
            c1.write(f"**{m['key']}**: {m['value']}")
            if c2.button("❌", key=f"mem_{m['id']}"):
                del_memory(m["id"])
                st.rerun()
    else:
        st.caption("No memories stored")
    
    st.markdown("---")
    new_key = st.text_input("Key", placeholder="e.g., name", key="mem_key")
    new_val = st.text_input("Value", placeholder="e.g., John", key="mem_val")
    if st.button("➕ Add Memory", use_container_width=True):
        if new_key and new_val:
            add_memory(new_key, new_val)
            st.success("Added!")
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# SYSTEM INFO
# ─────────────────────────────────────────────────────────────────────────────

st.sidebar.divider()
st.sidebar.caption(f"💻 {SYSTEM_OS} • 📁 ~/.antimatter_ai")

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ═══════════════════════════════════════════════════════════════════════════════

st.title("⚛️ Antimatter AI")
st.caption(f"{PERSONALITIES[st.session_state.pers]['name']} • {ORG} • \"{TAGLINE}\"")

# Create session if needed
if st.session_state.sid is None:
    st.session_state.sid = new_session()

# ─────────────────────────────────────────────────────────────────────────────
# TTS BUTTON
# ─────────────────────────────────────────────────────────────────────────────

if enable_tts and st.session_state.last:
    if st.button("🔊 Speak Last Response", use_container_width=True):
        with st.spinner("Speaking..."):
            rate = PERSONALITIES[st.session_state.pers]["rate"]
            speak(st.session_state.last, tts_voice, rate)

# ─────────────────────────────────────────────────────────────────────────────
# VOICE INPUT (STT)
# ─────────────────────────────────────────────────────────────────────────────

if enable_stt and STT_OK:
    col1, col2 = st.columns([4, 1])
    with col1:
        if st.button("🎤 Record Voice", use_container_width=True):
            with st.spinner("🎤 Listening..."):
                text, err = record_voice()
            if text:
                st.session_state.voice_text = text
                st.success(f"✅ Heard: \"{text}\"")
            elif err:
                st.warning(f"⚠️ {err}")
    with col2:
        if st.session_state.voice_text:
            if st.button("❌ Clear"):
                st.session_state.voice_text = ""
                st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# IMAGE GENERATION
# ─────────────────────────────────────────────────────────────────────────────

if enable_imagegen:
    with st.expander("🎨 Generate Image", expanded=False):
        st.caption("Create images from text descriptions (free, powered by Pollinations.ai)")
        
        img_prompt = st.text_input(
            "Describe the image you want:",
            placeholder="A futuristic city at sunset with flying cars...",
            key="img_prompt"
        )
        
        col1, col2 = st.columns([3, 1])
        with col1:
            generate_btn = st.button("🎨 Generate Image", use_container_width=True, type="primary")
        with col2:
            # Parse size
            if 'image_size' in dir():
                w, h = map(int, image_size.split("x"))
            else:
                w, h = 768, 768
        
        if generate_btn and img_prompt:
            with st.spinner("🎨 Generating image... (this may take 10-30 seconds)"):
                image_bytes, error = generate_image(img_prompt, w, h)
            
            if image_bytes:
                # Save the image
                filepath = save_generated_image(image_bytes, img_prompt, st.session_state.sid)
                
                # Display the image
                st.image(image_bytes, caption=img_prompt, use_container_width=True)
                st.success("✅ Image generated!")
                
                # Download button
                st.download_button(
                    "📥 Download Image",
                    image_bytes,
                    file_name=f"antimatter_image.png",
                    mime="image/png",
                    use_container_width=True
                )
                
                # Add to chat as context
                if st.button("💬 Add to conversation", use_container_width=True):
                    msg = f"[Generated image: {img_prompt}]"
                    st.session_state.msgs.append({"role": "user", "content": msg})
                    save_msg(st.session_state.sid, "user", msg)
                    st.rerun()
            
            elif error:
                st.error(f"❌ {error}")
        
        # Show recent generated images
        recent_images = get_session_images(st.session_state.sid)
        if recent_images:
            st.markdown("---")
            st.caption("Recent images in this session:")
            for prompt, filepath in recent_images[:3]:
                if Path(filepath).exists():
                    with st.expander(f"🖼️ {prompt[:40]}..."):
                        st.image(filepath, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# FILE UPLOAD
# ─────────────────────────────────────────────────────────────────────────────

with st.expander("📎 Upload File"):
    uploaded = st.file_uploader(
        "Supported: PDF, DOCX, TXT, MD, Code files",
        type=["pdf", "docx", "txt", "md", "py", "js", "ts", "html", "css", "json", "java", "c", "cpp", "go", "rs"]
    )
    
    if uploaded:
        file_bytes = uploaded.getvalue()
        text, ftype = extract_text(uploaded.name, file_bytes)
        
        if text:
            st.success(f"✅ Extracted from {uploaded.name} ({ftype})")
            
            with st.expander("📄 Preview"):
                st.text(text[:2000])
            
            if st.button("📥 Add to conversation", use_container_width=True, key="add_file"):
                save_upload(st.session_state.sid, uploaded.name, text)
                context_msg = f"[Uploaded file: {uploaded.name}]\n\n{text[:5000]}"
                st.session_state.msgs.append({"role": "user", "content": context_msg})
                save_msg(st.session_state.sid, "user", context_msg)
                st.success("✅ File added!")
                st.rerun()
        else:
            st.warning(f"Could not extract text ({ftype})")

# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY MESSAGES
# ─────────────────────────────────────────────────────────────────────────────

for m in st.session_state.msgs:
    avatar = "🧑‍💻" if m["role"] == "user" else "⚛️"
    with st.chat_message(m["role"], avatar=avatar):
        # Check if message contains image reference
        if m["content"].startswith("[Generated image:"):
            st.markdown(m["content"])
            # Try to show the image if it exists
            prompt_match = m["content"].replace("[Generated image: ", "").rstrip("]")
            images = get_session_images(st.session_state.sid)
            for p, fp in images:
                if p == prompt_match and Path(fp).exists():
                    st.image(fp, use_container_width=True)
                    break
        else:
            st.markdown(m["content"])

# ─────────────────────────────────────────────────────────────────────────────
# CHAT INPUT
# ─────────────────────────────────────────────────────────────────────────────

prompt = st.session_state.voice_text if st.session_state.voice_text else st.chat_input("Message Antimatter...")

if prompt:
    # Clear voice text
    if st.session_state.voice_text:
        st.session_state.voice_text = ""
    
    # Check if user wants to generate an image
    is_image_request = enable_imagegen and any(
        trigger in prompt.lower() 
        for trigger in ["generate image", "create image", "make image", "draw", "generate a picture", "create a picture"]
    )
    
    if is_image_request and enable_imagegen:
        # Extract the image description
        for trigger in ["generate image of", "create image of", "make image of", "draw", "generate a picture of", "create a picture of"]:
            if trigger in prompt.lower():
                img_description = prompt.lower().split(trigger)[-1].strip()
                break
        else:
            img_description = prompt
        
        st.session_state.msgs.append({"role": "user", "content": prompt})
        save_msg(st.session_state.sid, "user", prompt)
        
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(prompt)
        
        with st.chat_message("assistant", avatar="⚛️"):
            st.markdown(f"🎨 Generating image: *{img_description}*...")
            
            with st.spinner("Creating your image..."):
                if 'image_size' in dir():
                    w, h = map(int, image_size.split("x"))
                else:
                    w, h = 768, 768
                image_bytes, error = generate_image(img_description, w, h)
            
            if image_bytes:
                filepath = save_generated_image(image_bytes, img_description, st.session_state.sid)
                st.image(image_bytes, caption=img_description, use_container_width=True)
                response = f"Here's your generated image!\n\n*Prompt: {img_description}*"
                st.markdown(response)
                
                st.download_button(
                    "📥 Download",
                    image_bytes,
                    file_name="antimatter_image.png",
                    mime="image/png"
                )
            else:
                response = f"Sorry, I couldn't generate the image. Error: {error}"
                st.markdown(response)
        
        st.session_state.msgs.append({"role": "assistant", "content": response})
        st.session_state.last = response
        save_msg(st.session_state.sid, "assistant", response)
        st.rerun()
    
    else:
        # Normal chat
        if not st.session_state.msgs:
            update_title(st.session_state.sid, prompt[:40])
        
        st.session_state.msgs.append({"role": "user", "content": prompt})
        save_msg(st.session_state.sid, "user", prompt)
        
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(prompt)
        
        # Build system prompt
        sys_prompt = PERSONALITIES[st.session_state.pers]["prompt"]
        sys_prompt += "\n\nBe concise and helpful. If unsure, say so."
        
        if enable_imagegen:
            sys_prompt += "\n\nYou can generate images! If the user asks for an image, tell them to say 'generate image of [description]'."
        
        memories = get_memories()
        if memories:
            mem_text = "\n".join(f"- {m['key']}: {m['value']}" for m in memories)
            sys_prompt += f"\n\nUser information:\n{mem_text}"
        
        model_msgs = [{"role": "system", "content": sys_prompt}]
        model_msgs += st.session_state.msgs[-(max_pairs * 2):]
        
        with st.chat_message("assistant", avatar="⚛️"):
            response_box = st.empty()
            full_response = ""
            
            for chunk in chat_stream(model_msgs, context_size):
                full_response += chunk
                response_box.markdown(full_response + "▌")
            
            response_box.markdown(full_response)
        
        st.session_state.msgs.append({"role": "assistant", "content": full_response})
        st.session_state.last = full_response
        save_msg(st.session_state.sid, "assistant", full_response)
        st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────

st.divider()
st.caption(f"⚛️ {APP_NAME} v{VERSION} • {ORG} • Open Source • Powered by Ollama & Pollinations.ai")