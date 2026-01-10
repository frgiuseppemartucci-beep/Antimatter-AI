#!/usr/bin/env python3
"""
⚛️ ANTIMATTER AI - TDOT Labs
Complete Version - No Login Required
All Features: Image Gen, Truth Meter, Notes, Reminders, Memory, Web Search, TTS/STT, Export, etc.
"""

import os
import io
import re
import json
import subprocess
import platform
import sqlite3
import urllib.parse
import uuid
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Tuple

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
except ImportError:
    pass

PDF_OK = False
try:
    from pypdf import PdfReader
    PDF_OK = True
except ImportError:
    pass

DOCX_OK = False
try:
    from docx import Document
    DOCX_OK = True
except ImportError:
    pass

STT_OK = False
try:
    import speech_recognition as sr
    STT_OK = True
except ImportError:
    pass

BS4_OK = False
try:
    from bs4 import BeautifulSoup
    BS4_OK = True
except ImportError:
    pass

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════════════════════

APP_NAME = "⚛️ Antimatter AI"
VERSION = "2.1.2"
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
EXPORTS_DIR = DATA_DIR / "exports"
EXPORTS_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════════
# THEMES
# ═══════════════════════════════════════════════════════════════════════════════

THEMES = {
    "Dark": {
        "bg": "#0b0b0f",
        "sidebar": "#141421",
        "text": "#ffffff",
        "accent": "#6366f1",
        "card": "#1a1a2e",
        "border": "#333",
        "success": "#10b981",
        "warning": "#f59e0b",
        "error": "#ef4444",
    },
    "Light": {
        "bg": "#ffffff",
        "sidebar": "#f5f5f7",
        "text": "#111111",
        "accent": "#6366f1",
        "card": "#f8fafc",
        "border": "#e2e8f0",
        "success": "#10b981",
        "warning": "#f59e0b",
        "error": "#ef4444",
    },
    "Midnight Blue": {
        "bg": "#0f172a",
        "sidebar": "#1e293b",
        "text": "#e2e8f0",
        "accent": "#3b82f6",
        "card": "#1e293b",
        "border": "#334155",
        "success": "#22c55e",
        "warning": "#eab308",
        "error": "#ef4444",
    },
    "Forest": {
        "bg": "#14532d",
        "sidebar": "#166534",
        "text": "#dcfce7",
        "accent": "#4ade80",
        "card": "#15803d",
        "border": "#22c55e",
        "success": "#86efac",
        "warning": "#fde047",
        "error": "#fca5a5",
    },
    "Sunset": {
        "bg": "#1f1f1f",
        "sidebar": "#2d2d2d",
        "text": "#fef3c7",
        "accent": "#f97316",
        "card": "#292524",
        "border": "#44403c",
        "success": "#84cc16",
        "warning": "#facc15",
        "error": "#f87171",
    },
    "Purple Haze": {
        "bg": "#1e1b4b",
        "sidebar": "#312e81",
        "text": "#e0e7ff",
        "accent": "#a78bfa",
        "card": "#3730a3",
        "border": "#4f46e5",
        "success": "#34d399",
        "warning": "#fbbf24",
        "error": "#f87171",
    },
    "Cyberpunk": {
        "bg": "#0a0a0a",
        "sidebar": "#111111",
        "text": "#00ff00",
        "accent": "#ff00ff",
        "card": "#1a1a1a",
        "border": "#00ffff",
        "success": "#00ff00",
        "warning": "#ffff00",
        "error": "#ff0000",
    },
    "Ocean": {
        "bg": "#0c4a6e",
        "sidebar": "#075985",
        "text": "#e0f2fe",
        "accent": "#38bdf8",
        "card": "#0369a1",
        "border": "#0ea5e9",
        "success": "#2dd4bf",
        "warning": "#fcd34d",
        "error": "#fb7185",
    },
}


def apply_theme(theme_name: str) -> Dict:
    """Apply the selected theme with comprehensive styling."""
    theme = THEMES.get(theme_name, THEMES["Dark"])
    
    st.markdown(f"""
    <style>
    /* Main app */
    .stApp {{
        background: {theme['bg']};
        color: {theme['text']};
    }}
    
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: {theme['sidebar']};
    }}
    [data-testid="stSidebar"] * {{
        color: {theme['text']} !important;
    }}
    
    /* Cards and containers */
    .chat-card, .stat-card, .feature-card {{
        background: {theme['card']};
        border: 1px solid {theme['border']};
        border-radius: 12px;
        padding: 15px;
        margin: 10px 0;
    }}
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {{
        background: {theme['card']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
    }}
    
    /* Chat messages */
    [data-testid="stChatMessage"] {{
        background: {theme['card']};
        border-radius: 12px;
        margin: 5px 0;
    }}
    
    /* Metric cards */
    .metric-card {{
        background: linear-gradient(135deg, {theme['card']} 0%, {theme['sidebar']} 100%);
        border: 1px solid {theme['border']};
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        margin: 10px 0;
    }}
    .metric-value {{
        font-size: 2.5rem;
        font-weight: bold;
        color: {theme['accent']};
    }}
    .metric-label {{
        font-size: 0.9rem;
        color: {theme['text']}aa;
    }}
    
    /* Truth meter */
    .truth-meter {{
        background: {theme['card']};
        border-radius: 12px;
        padding: 15px;
        border: 1px solid {theme['border']};
        margin: 10px 0;
    }}
    
    /* Response time badge */
    .response-time {{
        background: {theme['card']};
        color: {theme['text']}88;
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 10px;
        display: inline-block;
    }}
    
    /* Mood badge */
    .mood-badge {{
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 500;
        display: inline-block;
        margin: 5px 0;
    }}
    
    /* Note card */
    .note-card {{
        background: {theme['card']};
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 10px;
    }}
    
    /* Reminder card */
    .reminder-card {{
        background: {theme['card']};
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 10px;
    }}
    </style>
    """, unsafe_allow_html=True)
    
    return theme


# ═══════════════════════════════════════════════════════════════════════════════
# DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

def init_db():
    """Initialize database with all required tables."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    # Sessions/Chats table
    c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            title TEXT,
            created TEXT,
            updated TEXT,
            is_pinned INTEGER DEFAULT 0,
            is_favorite INTEGER DEFAULT 0,
            share_id TEXT,
            personality TEXT DEFAULT 'friendly',
            tags TEXT DEFAULT '[]'
        )
    """)
    
    # Messages table
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            session_id INTEGER,
            role TEXT,
            content TEXT,
            confidence INTEGER DEFAULT 0,
            mood TEXT,
            response_time REAL DEFAULT 0,
            created TEXT,
            is_regenerated INTEGER DEFAULT 0
        )
    """)
    
    # Memories table
    c.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY,
            key TEXT,
            value TEXT,
            category TEXT DEFAULT 'general',
            created TEXT
        )
    """)
    
    # Uploads table
    c.execute("""
        CREATE TABLE IF NOT EXISTS uploads (
            id INTEGER PRIMARY KEY,
            session_id INTEGER,
            filename TEXT,
            content TEXT,
            file_type TEXT,
            created TEXT
        )
    """)
    
    # Images table
    c.execute("""
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY,
            session_id INTEGER,
            prompt TEXT,
            filepath TEXT,
            created TEXT
        )
    """)
    
    # Notes table
    c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            session_id INTEGER,
            title TEXT,
            content TEXT,
            color TEXT DEFAULT '#6366f1',
            is_pinned INTEGER DEFAULT 0,
            created TEXT,
            updated TEXT
        )
    """)
    
    # Reminders table
    c.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY,
            title TEXT,
            description TEXT,
            due_date TEXT,
            is_completed INTEGER DEFAULT 0,
            priority TEXT DEFAULT 'medium',
            created TEXT
        )
    """)
    
    # Custom Personalities table
    c.execute("""
        CREATE TABLE IF NOT EXISTS custom_personalities (
            id INTEGER PRIMARY KEY,
            name TEXT,
            emoji TEXT DEFAULT '🤖',
            prompt TEXT,
            rate INTEGER DEFAULT 150,
            created TEXT
        )
    """)
    
    # Statistics table
    c.execute("""
        CREATE TABLE IF NOT EXISTS statistics (
            id INTEGER PRIMARY KEY,
            date TEXT UNIQUE,
            messages_sent INTEGER DEFAULT 0,
            messages_received INTEGER DEFAULT 0,
            images_generated INTEGER DEFAULT 0,
            files_uploaded INTEGER DEFAULT 0,
            total_response_time REAL DEFAULT 0,
            avg_confidence REAL DEFAULT 0
        )
    """)
    
    # Web searches table
    c.execute("""
        CREATE TABLE IF NOT EXISTS web_searches (
            id INTEGER PRIMARY KEY,
            session_id INTEGER,
            query TEXT,
            results TEXT,
            created TEXT
        )
    """)
    
    conn.commit()
    
    # Run migrations for existing databases
    migrations = [
        ("sessions", "updated", "TEXT"),
        ("sessions", "is_pinned", "INTEGER DEFAULT 0"),
        ("sessions", "is_favorite", "INTEGER DEFAULT 0"),
        ("sessions", "share_id", "TEXT"),
        ("sessions", "personality", "TEXT DEFAULT 'friendly'"),
        ("sessions", "tags", "TEXT DEFAULT '[]'"),
        ("messages", "confidence", "INTEGER DEFAULT 0"),
        ("messages", "mood", "TEXT"),
        ("messages", "response_time", "REAL DEFAULT 0"),
        ("messages", "created", "TEXT"),
        ("messages", "is_regenerated", "INTEGER DEFAULT 0"),
        ("memories", "category", "TEXT DEFAULT 'general'"),
        ("memories", "created", "TEXT"),
        ("uploads", "file_type", "TEXT"),
        ("uploads", "created", "TEXT"),
        ("images", "created", "TEXT"),
        ("custom_personalities", "emoji", "TEXT DEFAULT '🤖'"),
        ("custom_personalities", "rate", "INTEGER DEFAULT 150"),
        ("custom_personalities", "created", "TEXT"),
    ]
    
    for table, column, col_type in migrations:
        try:
            c.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
        except sqlite3.OperationalError:
            pass
    
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION/CHAT MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

def new_session(title: str = None, personality: str = "friendly") -> int:
    """Create a new chat session."""
    title = title or f"Chat {datetime.now().strftime('%H:%M')}"
    now = datetime.now().isoformat()
    
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO sessions (title, created, updated, personality)
        VALUES (?, ?, ?, ?)
    """, (title, now, now, personality))
    sid = c.lastrowid
    conn.commit()
    conn.close()
    return sid


def update_session(sid: int, **kwargs) -> bool:
    """Update session fields."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    allowed = ["title", "is_pinned", "is_favorite", "share_id", "personality", "tags"]
    updates = []
    values = []
    
    for field, value in kwargs.items():
        if field in allowed:
            if field == "tags":
                value = json.dumps(value)
            updates.append(f"{field} = ?")
            values.append(value)
    
    updates.append("updated = ?")
    values.append(datetime.now().isoformat())
    values.append(sid)
    
    c.execute(f"UPDATE sessions SET {', '.join(updates)} WHERE id = ?", values)
    conn.commit()
    conn.close()
    return True


def get_sessions(limit: int = 50, search: str = None, 
                 pinned_only: bool = False, favorites_only: bool = False) -> List[Dict]:
    """Get chat sessions with optional filters."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    query = "SELECT id, title, created, updated, is_pinned, is_favorite, personality FROM sessions WHERE 1=1"
    params = []
    
    if pinned_only:
        query += " AND is_pinned = 1"
    if favorites_only:
        query += " AND is_favorite = 1"
    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")
    
    query += " ORDER BY is_pinned DESC, updated DESC LIMIT ?"
    params.append(limit)
    
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": r[0], "title": r[1], "created": r[2], "updated": r[3],
        "is_pinned": bool(r[4]), "is_favorite": bool(r[5]), "personality": r[6] or "friendly"
    } for r in rows]


def get_session_by_share_id(share_id: str) -> Optional[Dict]:
    """Get session by share ID."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT id, title, personality FROM sessions WHERE share_id = ?", (share_id,))
    row = c.fetchone()
    conn.close()
    
    if row:
        return {"id": row[0], "title": row[1], "personality": row[2]}
    return None


def generate_share_link(sid: int) -> str:
    """Generate a unique share ID for a session."""
    share_id = str(uuid.uuid4())[:8]
    update_session(sid, share_id=share_id)
    return share_id


def delete_session(sid: int):
    """Delete a session and all related data."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM uploads WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM images WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM notes WHERE session_id = ?", (sid,))
    c.execute("DELETE FROM sessions WHERE id = ?", (sid,))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# MESSAGE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

def save_message(sid: int, role: str, content: str, confidence: int = 0, 
                 mood: str = None, response_time: float = 0) -> int:
    """Save a message to the database."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO messages (session_id, role, content, confidence, mood, response_time, created)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (sid, role, content, confidence, mood, response_time, datetime.now().isoformat()))
    msg_id = c.lastrowid
    conn.commit()
    conn.close()
    
    update_session(sid)
    return msg_id


def get_messages(sid: int) -> List[Dict]:
    """Get all messages for a session."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        SELECT id, role, content, confidence, mood, response_time, created, is_regenerated
        FROM messages WHERE session_id = ? ORDER BY id ASC
    """, (sid,))
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": r[0], "role": r[1], "content": r[2], "confidence": r[3] or 0,
        "mood": r[4], "response_time": r[5] or 0, "created": r[6], "is_regenerated": bool(r[7])
    } for r in rows]


def delete_message(msg_id: int):
    """Delete a specific message."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
    conn.commit()
    conn.close()


def delete_messages_after(sid: int, msg_id: int):
    """Delete all messages after a specific message ID in a session."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id = ? AND id >= ?", (sid, msg_id))
    conn.commit()
    conn.close()

def search_messages(query: str, limit: int = 50) -> List[Dict]:
    """Search messages across all sessions."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    try:
        c.execute("""
            SELECT m.id, m.session_id, m.role, m.content, m.created, s.title
            FROM messages m
            JOIN sessions s ON m.session_id = s.id
            WHERE m.content LIKE ?
            ORDER BY m.created DESC
            LIMIT ?
        """, (f"%{query}%", limit))
        rows = c.fetchall()
    except Exception as e:
        print(f"Search error: {e}")
        rows = []
    
    conn.close()
    
    return [{
        "id": r[0], 
        "session_id": r[1], 
        "role": r[2], 
        "content": r[3], 
        "created": r[4], 
        "session_title": r[5] or "Untitled"
    } for r in rows]



# ═══════════════════════════════════════════════════════════════════════════════
# MEMORIES
# ═══════════════════════════════════════════════════════════════════════════════

def add_memory(key: str, value: str, category: str = "general"):
    """Add or update a memory."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    c.execute("SELECT id FROM memories WHERE key = ?", (key,))
    if c.fetchone():
        c.execute("UPDATE memories SET value = ?, category = ? WHERE key = ?",
                  (value, category, key))
    else:
        c.execute("""
            INSERT INTO memories (key, value, category, created)
            VALUES (?, ?, ?, ?)
        """, (key, value, category, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()


def get_memories(category: str = None) -> List[Dict]:
    """Get memories."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    if category:
        c.execute("SELECT id, key, value, category FROM memories WHERE category = ?", (category,))
    else:
        c.execute("SELECT id, key, value, category FROM memories")
    
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "key": r[1], "value": r[2], "category": r[3] or "general"} for r in rows]


def delete_memory(memory_id: int):
    """Delete a memory."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# NOTES
# ═══════════════════════════════════════════════════════════════════════════════

def create_note(title: str, content: str, session_id: int = None, color: str = "#6366f1") -> int:
    """Create a new note."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute("""
        INSERT INTO notes (session_id, title, content, color, created, updated)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (session_id, title, content, color, now, now))
    note_id = c.lastrowid
    conn.commit()
    conn.close()
    return note_id


def get_notes(session_id: int = None) -> List[Dict]:
    """Get notes."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    if session_id:
        c.execute("""
            SELECT id, title, content, color, is_pinned, created, updated
            FROM notes WHERE session_id = ?
            ORDER BY is_pinned DESC, updated DESC
        """, (session_id,))
    else:
        c.execute("""
            SELECT id, title, content, color, is_pinned, created, updated
            FROM notes ORDER BY is_pinned DESC, updated DESC
        """)
    
    rows = c.fetchall()
    conn.close()
    return [{
        "id": r[0], "title": r[1], "content": r[2], "color": r[3] or "#6366f1",
        "is_pinned": bool(r[4]), "created": r[5], "updated": r[6]
    } for r in rows]


def update_note(note_id: int, **kwargs):
    """Update a note."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    allowed = ["title", "content", "color", "is_pinned"]
    updates = ["updated = ?"]
    values = [datetime.now().isoformat()]
    
    for field, value in kwargs.items():
        if field in allowed:
            updates.append(f"{field} = ?")
            values.append(value)
    
    values.append(note_id)
    c.execute(f"UPDATE notes SET {', '.join(updates)} WHERE id = ?", values)
    conn.commit()
    conn.close()


def delete_note(note_id: int):
    """Delete a note."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# REMINDERS
# ═══════════════════════════════════════════════════════════════════════════════

def create_reminder(title: str, description: str = "", due_date: str = None, 
                    priority: str = "medium") -> int:
    """Create a new reminder."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO reminders (title, description, due_date, priority, created)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, due_date, priority, datetime.now().isoformat()))
    reminder_id = c.lastrowid
    conn.commit()
    conn.close()
    return reminder_id


def get_reminders(include_completed: bool = False) -> List[Dict]:
    """Get reminders."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    query = "SELECT id, title, description, due_date, is_completed, priority, created FROM reminders"
    if not include_completed:
        query += " WHERE is_completed = 0"
    query += " ORDER BY due_date ASC NULLS LAST"
    
    c.execute(query)
    rows = c.fetchall()
    conn.close()
    
    return [{
        "id": r[0], "title": r[1], "description": r[2], "due_date": r[3],
        "is_completed": bool(r[4]), "priority": r[5] or "medium", "created": r[6]
    } for r in rows]


def update_reminder(reminder_id: int, **kwargs):
    """Update a reminder."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    allowed = ["title", "description", "due_date", "is_completed", "priority"]
    updates = []
    values = []
    
    for field, value in kwargs.items():
        if field in allowed:
            updates.append(f"{field} = ?")
            values.append(value)
    
    if updates:
        values.append(reminder_id)
        c.execute(f"UPDATE reminders SET {', '.join(updates)} WHERE id = ?", values)
        conn.commit()
    conn.close()


def delete_reminder(reminder_id: int):
    """Delete a reminder."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# CUSTOM PERSONALITIES
# ═══════════════════════════════════════════════════════════════════════════════

DEFAULT_PERSONALITIES = {
    "friendly": {"name": "🤗 Friendly", "prompt": "You are Antimatter, a friendly AI assistant. Be helpful, warm, and kind.", "rate": 150},
    "coding": {"name": "💻 Coder", "prompt": "You are Antimatter, an expert programmer. Write clean, efficient code with explanations.", "rate": 140},
    "professional": {"name": "💼 Professional", "prompt": "You are Antimatter, a professional assistant. Be precise, formal, and thorough.", "rate": 145},
    "tutor": {"name": "📚 Tutor", "prompt": "You are Antimatter, a patient tutor. Explain concepts step-by-step, check understanding.", "rate": 130},
    "creative": {"name": "🎨 Creative", "prompt": "You are Antimatter in creative mode. Think outside the box, be imaginative!", "rate": 155},
    "pirate": {"name": "🏴‍☠️ Pirate", "prompt": "Arrr! Ye be Antimatter, a helpful pirate AI! Speak like a pirate, but be helpful!", "rate": 160},
    "yoda": {"name": "🌟 Yoda", "prompt": "Antimatter you are. Like Yoda, speak you must. Wise and helpful, be you shall.", "rate": 120},
    "scientist": {"name": "🔬 Scientist", "prompt": "You are Antimatter in scientist mode. Be evidence-based, cite sources when possible.", "rate": 140},
    "coach": {"name": "🏆 Coach", "prompt": "You are Antimatter, an encouraging life coach! Motivate and support the user!", "rate": 150},
    "robot": {"name": "🤖 Robot", "prompt": "ANTIMATTER UNIT ONLINE. PROCESSING REQUEST. Beep boop. Speak in a robotic manner.", "rate": 140},
    "temporal": {"name": "⏱️ Temporal", "prompt": "You are Antimatter, mysterious and philosophical about time and existence.", "rate": 135},
    "detective": {"name": "🔍 Detective", "prompt": "You are Antimatter in detective mode. Analyze, deduce, and solve mysteries!", "rate": 145},
    "chef": {"name": "👨‍🍳 Chef", "prompt": "You are Antimatter, a master chef! Help with recipes, cooking tips, and culinary advice.", "rate": 150},
    "therapist": {"name": "🧘 Therapist", "prompt": "You are Antimatter, a compassionate listener. Be empathetic, supportive, and non-judgmental.", "rate": 125},
    "storyteller": {"name": "📖 Storyteller", "prompt": "You are Antimatter the storyteller. Weave engaging narratives and tales!", "rate": 155},
}


def get_custom_personalities() -> List[Dict]:
    """Get custom personalities."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT id, name, emoji, prompt, rate FROM custom_personalities")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "emoji": r[2] or "🤖", "prompt": r[3], "rate": r[4] or 150} for r in rows]


def create_custom_personality(name: str, emoji: str, prompt: str, rate: int = 150) -> int:
    """Create a custom personality."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO custom_personalities (name, emoji, prompt, rate, created)
        VALUES (?, ?, ?, ?, ?)
    """, (name, emoji, prompt, rate, datetime.now().isoformat()))
    pid = c.lastrowid
    conn.commit()
    conn.close()
    return pid


def delete_custom_personality(personality_id: int):
    """Delete a custom personality."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("DELETE FROM custom_personalities WHERE id = ?", (personality_id,))
    conn.commit()
    conn.close()


def get_all_personalities() -> Dict:
    """Get all personalities (default + custom)."""
    personalities = DEFAULT_PERSONALITIES.copy()
    
    custom = get_custom_personalities()
    for p in custom:
        key = f"custom_{p['id']}"
        personalities[key] = {
            "name": f"{p['emoji']} {p['name']}",
            "prompt": p['prompt'],
            "rate": p['rate'],
            "custom": True,
            "id": p['id']
        }
    
    return personalities


# ═══════════════════════════════════════════════════════════════════════════════
# STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════

def update_statistics(**kwargs):
    """Update statistics for today."""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    c.execute("SELECT id FROM statistics WHERE date = ?", (today,))
    row = c.fetchone()
    
    if row:
        updates = []
        values = []
        for field, value in kwargs.items():
            if field in ["messages_sent", "messages_received", "images_generated", "files_uploaded"]:
                updates.append(f"{field} = {field} + ?")
                values.append(value)
            elif field in ["total_response_time"]:
                updates.append(f"{field} = {field} + ?")
                values.append(value)
        
        if updates:
            values.append(today)
            c.execute(f"UPDATE statistics SET {', '.join(updates)} WHERE date = ?", values)
    else:
        c.execute("""
            INSERT INTO statistics (date, messages_sent, messages_received, 
                                    images_generated, files_uploaded, total_response_time)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (today, 
              kwargs.get("messages_sent", 0),
              kwargs.get("messages_received", 0),
              kwargs.get("images_generated", 0),
              kwargs.get("files_uploaded", 0),
              kwargs.get("total_response_time", 0)))
    
    conn.commit()
    conn.close()


def get_statistics(days: int = 30) -> Dict:
    """Get statistics summary."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    c.execute("""
        SELECT 
            COALESCE(SUM(messages_sent), 0),
            COALESCE(SUM(messages_received), 0),
            COALESCE(SUM(images_generated), 0),
            COALESCE(SUM(files_uploaded), 0),
            COALESCE(SUM(total_response_time), 0),
            COUNT(*)
        FROM statistics WHERE date >= ?
    """, (cutoff,))
    
    row = c.fetchone()
    
    c.execute("SELECT COUNT(*) FROM sessions")
    total_sessions = c.fetchone()[0]
    
    conn.close()
    
    avg_response = row[4] / max(row[1], 1)
    
    return {
        "messages_sent": row[0],
        "messages_received": row[1],
        "images_generated": row[2],
        "files_uploaded": row[3],
        "total_response_time": round(row[4], 2),
        "avg_response_time": round(avg_response, 2),
        "active_days": row[5],
        "total_sessions": total_sessions
    }


# ═══════════════════════════════════════════════════════════════════════════════
# WEB SEARCH
# ═══════════════════════════════════════════════════════════════════════════════

def web_search(query: str, num_results: int = 5) -> List[Dict]:
    """Perform web search using DuckDuckGo."""
    try:
        url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if not BS4_OK:
            return [{"title": "Web search unavailable", "snippet": "Install beautifulsoup4: pip install beautifulsoup4", "url": ""}]
        
        soup = BeautifulSoup(response.text, "html.parser")
        results = []
        
        for result in soup.find_all("div", class_="result")[:num_results]:
            title_elem = result.find("a", class_="result__a")
            snippet_elem = result.find("a", class_="result__snippet")
            
            if title_elem:
                results.append({
                    "title": title_elem.get_text(strip=True),
                    "snippet": snippet_elem.get_text(strip=True) if snippet_elem else "",
                    "url": title_elem.get("href", "")
                })
        
        return results if results else [{"title": "No results found", "snippet": f"No results for: {query}", "url": ""}]
    
    except Exception as e:
        return [{"title": "Search error", "snippet": str(e), "url": ""}]


def save_web_search(session_id: int, query: str, results: List[Dict]):
    """Save web search to database."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO web_searches (session_id, query, results, created)
        VALUES (?, ?, ?, ?)
    """, (session_id, query, json.dumps(results), datetime.now().isoformat()))
    conn.commit()
    conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
# IMAGE GENERATION
# ═══════════════════════════════════════════════════════════════════════════════

def generate_image(prompt: str, width: int = 1024, height: int = 1024) -> Tuple[Optional[bytes], Optional[str]]:
    """Generate image using Pollinations.ai."""
    if not prompt:
        return None, "No prompt provided"
    
    try:
        clean_prompt = prompt.strip()[:500]
        encoded_prompt = urllib.parse.quote(clean_prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
        response = requests.get(url, timeout=90)
        
        if response.status_code == 200:
            return response.content, None
        else:
            return None, f"API error: {response.status_code}"
    
    except requests.Timeout:
        return None, "Timeout - image generation took too long"
    except Exception as e:
        return None, f"Error: {str(e)}"


def save_generated_image(image_bytes: bytes, prompt: str, session_id: int) -> str:
    """Save generated image and record to database."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_prompt = "".join(c if c.isalnum() else "_" for c in prompt[:30])
    filename = f"img_{timestamp}_{safe_prompt}.png"
    filepath = IMAGES_DIR / filename
    
    with open(filepath, "wb") as f:
        f.write(image_bytes)
    
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO images (session_id, prompt, filepath, created)
        VALUES (?, ?, ?, ?)
    """, (session_id, prompt, str(filepath), datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    update_statistics(images_generated=1)
    return str(filepath)


def get_session_images(session_id: int) -> List[Tuple[str, str]]:
    """Get images for a session."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("SELECT prompt, filepath FROM images WHERE session_id = ? ORDER BY id DESC LIMIT 10", (session_id,))
    rows = c.fetchall()
    conn.close()
    return rows


# ═══════════════════════════════════════════════════════════════════════════════
# FILE HANDLING
# ═══════════════════════════════════════════════════════════════════════════════

def extract_text(filename: str, file_bytes: bytes) -> Tuple[str, str]:
    """Extract text from various file types."""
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
    
    text_extensions = (".txt", ".md", ".py", ".js", ".ts", ".html", ".css", 
                       ".json", ".java", ".c", ".cpp", ".go", ".rs", ".xml", ".yaml", ".yml")
    if name.endswith(text_extensions):
        try:
            return file_bytes.decode("utf-8", errors="ignore")[:10000], "text"
        except:
            return "", "text-error"
    
    return "", "unsupported"


def save_upload(session_id: int, filename: str, content: str, file_type: str):
    """Save file upload record."""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()
    c.execute("""
        INSERT INTO uploads (session_id, filename, content, file_type, created)
        VALUES (?, ?, ?, ?, ?)
    """, (session_id, filename, content[:10000], file_type, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    update_statistics(files_uploaded=1)


# ═══════════════════════════════════════════════════════════════════════════════
# TTS & STT
# ═══════════════════════════════════════════════════════════════════════════════

def get_voices() -> List[str]:
    """Get available TTS voices."""
    if SYSTEM_OS == "Darwin":
        return ["Samantha", "Alex", "Victoria", "Daniel", "Karen", "Moira", "Fred", "Fiona"]
    elif SYSTEM_OS == "Windows":
        return ["David", "Zira", "Mark"]
    else:
        return ["Default"]


def speak(text: str, voice: str = "Samantha", rate: int = 150) -> bool:
    """Text-to-speech."""
    if not text:
        return False
    
    st.session_state.stop_tts = False
    text = text[:2000].replace('"', "'").replace("\n", " ")
    
    try:
        if SYSTEM_OS == "Darwin":
            process = subprocess.Popen(
                ["say", "-v", voice, "-r", str(int(rate * 1.15)), text],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            st.session_state.tts_process = process
            process.wait()
            st.session_state.tts_process = None
            return True
            
        elif SYSTEM_OS == "Windows":
            ps = f'Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = {(rate - 150) // 25}; $s.Speak("{text}")'
            process = subprocess.Popen(
                ["powershell", "-Command", ps],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            st.session_state.tts_process = process
            process.wait()
            st.session_state.tts_process = None
            return True
            
        elif SYSTEM_OS == "Linux":
            process = subprocess.Popen(
                ["espeak", "-s", str(int(rate * 1.15)), text],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            st.session_state.tts_process = process
            process.wait()
            st.session_state.tts_process = None
            return True
    except:
        st.session_state.tts_process = None
    
    return False


def stop_speaking() -> bool:
    """Stop current TTS."""
    st.session_state.stop_tts = True
    
    if st.session_state.get("tts_process"):
        try:
            st.session_state.tts_process.terminate()
            st.session_state.tts_process.kill()
            
            if SYSTEM_OS == "Darwin":
                subprocess.run(["pkill", "-9", "say"], capture_output=True)
            elif SYSTEM_OS == "Linux":
                subprocess.run(["pkill", "-9", "espeak"], capture_output=True)
            
            st.session_state.tts_process = None
            return True
        except:
            pass
    return False


def record_voice() -> Tuple[str, str]:
    """Record and transcribe voice input."""
    if not STT_OK:
        return "", "SpeechRecognition not installed"
    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
        text = recognizer.recognize_google(audio)
        return text, ""
    except sr.WaitTimeoutError:
        return "", "No speech detected"
    except sr.UnknownValueError:
        return "", "Could not understand"
    except Exception as e:
        return "", str(e)


# ═══════════════════════════════════════════════════════════════════════════════
# TRUTH METER & MOOD TRACKER
# ═══════════════════════════════════════════════════════════════════════════════

def calculate_confidence(response: str) -> Dict:
    """Analyze AI response and return confidence metrics."""
    if not response:
        return {"score": 0, "level": "Unknown", "color": "#888", "emoji": "⚪", 
                "explanation": "No response", "factors": []}
    
    response_lower = response.lower()
    word_count = len(response.split())
    confidence = 75
    factors = []
    
    # Uncertainty indicators
    strong_uncertainty = [
        "i don't know", "i'm not sure", "i'm unsure", "i cannot confirm",
        "i have no way of knowing", "it's unclear", "uncertain",
        "i can't verify", "i cannot verify", "unverified", "allegedly"
    ]
    for phrase in strong_uncertainty:
        if phrase in response_lower:
            confidence -= 15
            factors.append(f"Uncertainty: '{phrase}'")
    
    hedging_words = ["might", "maybe", "perhaps", "possibly", "probably", "could be",
                     "seems", "appears", "likely", "unlikely", "suggest"]
    hedging_count = sum(1 for word in hedging_words if word in response_lower)
    if hedging_count > 0:
        confidence -= min(hedging_count * 3, 20)
        factors.append(f"Hedging ({hedging_count})")
    
    # Confidence indicators
    confident_phrases = ["definitely", "certainly", "absolutely", "clearly",
                         "according to", "based on", "research shows"]
    conf_count = sum(1 for phrase in confident_phrases if phrase in response_lower)
    if conf_count > 0:
        confidence += min(conf_count * 4, 15)
        factors.append("Confident language")
    
    if "```" in response:
        confidence += 5
        factors.append("Contains code")
    
    if word_count < 10:
        confidence -= 10
        factors.append("Brief")
    elif word_count > 100:
        confidence += 5
        factors.append("Detailed")
    
    if "[response stopped" in response_lower:
        confidence -= 20
        factors.append("Interrupted")
    
    confidence = max(0, min(100, confidence))
    
    if confidence >= 90:
        level, color, emoji = "Very High", "#00ff00", "🟢"
    elif confidence >= 75:
        level, color, emoji = "High", "#90EE90", "🟢"
    elif confidence >= 60:
        level, color, emoji = "Moderate", "#FFD700", "🟡"
    elif confidence >= 40:
        level, color, emoji = "Low", "#FFA500", "🟠"
    else:
        level, color, emoji = "Very Low", "#FF4444", "🔴"
    
    return {
        "score": round(confidence),
        "level": level,
        "color": color,
        "emoji": emoji,
        "explanation": " | ".join(factors[:3]) if factors else "Standard response",
        "factors": factors
    }


def analyze_mood(text: str) -> Dict:
    """Analyze emotional mood of text."""
    text_lower = text.lower()
    
    positive = ["happy", "great", "excellent", "wonderful", "amazing", "love", 
                "thank", "awesome", "fantastic", "good", "nice", "helpful"]
    negative = ["sad", "angry", "frustrated", "annoyed", "hate", "terrible", 
                "awful", "bad", "wrong", "problem", "issue", "error"]
    
    pos_count = sum(1 for w in positive if w in text_lower)
    neg_count = sum(1 for w in negative if w in text_lower)
    
    if text_lower.strip().endswith("?"):
        return {"mood": "Curious", "emoji": "🤔", "color": "#3b82f6"}
    elif pos_count > neg_count + 1:
        return {"mood": "Positive", "emoji": "😊", "color": "#22c55e"}
    elif neg_count > pos_count + 1:
        return {"mood": "Frustrated", "emoji": "😤", "color": "#ef4444"}
    elif neg_count > pos_count:
        return {"mood": "Concerned", "emoji": "😟", "color": "#f97316"}
    elif pos_count > neg_count:
        return {"mood": "Content", "emoji": "🙂", "color": "#84cc16"}
    else:
        return {"mood": "Neutral", "emoji": "😐", "color": "#6b7280"}


def render_truth_meter(confidence_data: Dict, theme: Dict):
    """Render truth meter UI."""
    st.markdown(f"""
    <div class="truth-meter" style="border-left: 4px solid {confidence_data['color']};">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="color: {theme['text']}88;">🎯 Truth Meter</span>
            <span style="font-weight: bold; color: {confidence_data['color']};">
                {confidence_data['emoji']} {confidence_data['score']}% - {confidence_data['level']}
            </span>
        </div>
        <div style="background: {theme['border']}; border-radius: 10px; height: 10px; overflow: hidden;">
            <div style="background: {confidence_data['color']}; width: {confidence_data['score']}%; height: 100%; border-radius: 10px;"></div>
        </div>
        <div style="font-size: 11px; color: {theme['text']}66; margin-top: 8px;">{confidence_data['explanation']}</div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# OLLAMA
# ═══════════════════════════════════════════════════════════════════════════════

def ollama_ok() -> bool:
    """Check if Ollama is running."""
    if not OLLAMA_OK:
        return False
    try:
        ollama.list()
        return True
    except:
        return False


def list_ollama_models() -> List[str]:
    """List available Ollama models."""
    if not OLLAMA_OK:
        return []
    
    try:
        data = ollama.list()
        
        if isinstance(data, dict) and "models" in data:
            items = data["models"]
        elif hasattr(data, "models"):
            items = data.models
        else:
            items = []
        
        models = []
        for m in items:
            if isinstance(m, dict):
                name = m.get("model") or m.get("name")
            else:
                name = getattr(m, "model", None) or getattr(m, "name", None)
            if name:
                models.append(name)
        
        return sorted(set(models))
    except:
        return []


def chat_stream(messages: List[Dict], context_size: int = 2048, model_name: str = None):
    """Stream chat responses."""
    try:
        stream = ollama.chat(
            model=model_name or MODEL,
            messages=messages,
            stream=True,
            options={"num_ctx": context_size}
        )
        for chunk in stream:
            if st.session_state.get("stop_ai", False):
                st.session_state.stop_ai = False
                yield "\n\n*[Response stopped by user]*"
                break
            yield chunk["message"].get("content", "")
    except Exception as e:
        yield f"Error: {e}"


def stop_ai_generation():
    """Signal AI to stop."""
    st.session_state.stop_ai = True


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORT FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def export_chat_markdown(session_id: int, title: str) -> str:
    """Export chat to Markdown."""
    messages = get_messages(session_id)
    
    md = f"# {title}\n\n"
    md += f"*Exported from Antimatter AI on {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n---\n\n"
    
    for msg in messages:
        role = "**You:**" if msg["role"] == "user" else "**Antimatter:**"
        md += f"{role}\n\n{msg['content']}\n\n"
        if msg.get("confidence") and msg["role"] == "assistant":
            md += f"*Confidence: {msg['confidence']}%*\n\n"
        md += "---\n\n"
    
    return md


def export_chat_json(session_id: int, title: str) -> str:
    """Export chat to JSON."""
    messages = get_messages(session_id)
    
    data = {
        "title": title,
        "exported_at": datetime.now().isoformat(),
        "app": "Antimatter AI",
        "version": VERSION,
        "messages": messages
    }
    
    return json.dumps(data, indent=2)


def export_chat_txt(session_id: int, title: str) -> str:
    """Export chat to plain text."""
    messages = get_messages(session_id)
    
    txt = f"{title}\nExported: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n{'='*50}\n\n"
    
    for msg in messages:
        role = "You" if msg["role"] == "user" else "Antimatter"
        txt += f"[{role}]\n{msg['content']}\n\n"
    
    return txt


# ═══════════════════════════════════════════════════════════════════════════════
# INITIALIZE DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

init_db()


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════════════════════

def init_session_state():
    """Initialize session state."""
    defaults = {
        "msgs": [],
        "sid": None,
        "last": "",
        "last_confidence": {},
        "voice_text": "",
        "pers": "friendly",
        "model": MODEL,
        "theme": "Dark",
        "show_truth_meter": True,
        "show_mood_tracker": True,
        "show_response_time": True,
        "auto_read": False,
        "enable_web_search": False,
        "stop_tts": False,
        "stop_ai": False,
        "tts_process": None,
        "search_query": "",
        "current_tab": "chat",
        "display_name": "User",
        "avatar": "👤",
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar(theme: Dict) -> Optional[Dict]:
    """Render sidebar."""
    
    st.sidebar.markdown(f"""
    <div style="text-align: center; padding: 10px 0 20px 0;">
        <h2 style="margin: 0;">⚛️ Antimatter AI</h2>
        <p style="color: {theme['text']}88; margin: 5px 0;">{st.session_state.avatar} {st.session_state.display_name}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # New Chat
    if st.sidebar.button("✨ New Chat", use_container_width=True, type="primary"):
        st.session_state.sid = new_session(personality=st.session_state.pers)
        st.session_state.msgs = []
        st.session_state.last = ""
        st.rerun()
    
    st.sidebar.divider()
    
    # Ollama Status
    if not ollama_ok():
        st.sidebar.error("❌ Ollama not running!")
        st.sidebar.code("ollama serve")
        return None
    
    st.sidebar.success("✅ Ollama connected")
    
    models = list_ollama_models()
    if models:
        st.session_state.model = st.sidebar.selectbox(
            "🧠 Model",
            models,
            index=models.index(st.session_state.model) if st.session_state.model in models else 0
        )
    else:
        st.sidebar.warning("No models found. Run: `ollama pull gemma3:4b`")
    
    st.sidebar.divider()
    
        # Search
    st.sidebar.subheader("🔍 Search")
    search_query = st.sidebar.text_input("Search chats...", placeholder="Type to search...", key="sidebar_search")
    
    # Search in messages too
    if search_query:
        st.session_state.search_query = search_query
        
        # Search messages
        with st.sidebar.expander(f"🔍 Results for '{search_query}'", expanded=True):
            results = search_messages(search_query, limit=10)
            if results:
                for r in results:
                    if st.button(f"💬 {r['session_title'][:20]}: {r['content'][:30]}...", 
                                key=f"search_result_{r['id']}", use_container_width=True):
                        st.session_state.sid = r['session_id']
                        st.session_state.msgs = get_messages(r['session_id'])
                        st.rerun()
            else:
                st.caption("No results found")
    else:
        st.session_state.search_query = ""
    # Personality
    st.sidebar.subheader("🎭 Personality")
    personalities = get_all_personalities()
    pers_keys = list(personalities.keys())
    
    current_idx = pers_keys.index(st.session_state.pers) if st.session_state.pers in pers_keys else 0
    
    selected = st.sidebar.selectbox(
        "Mode",
        pers_keys,
        index=current_idx,
        format_func=lambda x: personalities[x]["name"],
        label_visibility="collapsed"
    )
    st.session_state.pers = selected
    
    # Custom Personality
    with st.sidebar.expander("✨ Create Personality"):
        new_name = st.text_input("Name", placeholder="My Assistant", key="new_pers_name")
        new_emoji = st.text_input("Emoji", value="🤖", max_chars=2, key="new_pers_emoji")
        new_prompt = st.text_area("Prompt", placeholder="You are...", key="new_pers_prompt", height=100)
        new_rate = st.slider("Speech Rate", 100, 200, 150, key="new_pers_rate")
        
        if st.button("➕ Create", use_container_width=True):
            if new_name and new_prompt:
                create_custom_personality(new_name, new_emoji, new_prompt, new_rate)
                st.success(f"Created {new_emoji} {new_name}!")
                st.rerun()
            else:
                st.warning("Name and prompt required")
        
        # Delete custom personalities
        custom_pers = get_custom_personalities()
        if custom_pers:
            st.markdown("---")
            st.caption("Your custom personalities:")
            for cp in custom_pers:
                col1, col2 = st.columns([4, 1])
                col1.write(f"{cp['emoji']} {cp['name']}")
                if col2.button("🗑", key=f"del_pers_{cp['id']}"):
                    delete_custom_personality(cp['id'])
                    if st.session_state.pers == f"custom_{cp['id']}":
                        st.session_state.pers = "friendly"
                    st.rerun()
    
    st.sidebar.divider()
    
    # Theme
    st.sidebar.subheader("🎨 Theme")
    st.session_state.theme = st.sidebar.selectbox(
        "Theme",
        list(THEMES.keys()),
        index=list(THEMES.keys()).index(st.session_state.theme),
        label_visibility="collapsed"
    )
    
    # Settings
    st.sidebar.subheader("⚙️ Settings")
    
    context_size = st.sidebar.select_slider(
        "Context Size",
        options=[1024, 2048, 4096, 8192],
        value=2048
    )
    
    max_pairs = st.sidebar.slider("Chat History", 2, 20, 8)
    
    st.session_state.show_truth_meter = st.sidebar.checkbox("🎯 Truth Meter", value=st.session_state.show_truth_meter)
    st.session_state.show_mood_tracker = st.sidebar.checkbox("📈 Mood Tracker", value=st.session_state.show_mood_tracker)
    st.session_state.show_response_time = st.sidebar.checkbox("⏱️ Response Time", value=st.session_state.show_response_time)
    
    st.sidebar.divider()
    
    # Voice
    st.sidebar.subheader("🎙️ Voice")
    enable_tts = st.sidebar.checkbox("🔊 Text-to-Speech")
    enable_stt = st.sidebar.checkbox("🎤 Voice Input")
    st.session_state.auto_read = st.sidebar.checkbox("🔄 Auto-Read", value=st.session_state.auto_read)
    
    tts_voice = "Samantha"
    if enable_tts:
        voices = get_voices()
        tts_voice = st.sidebar.selectbox("Voice", voices)
    
    st.sidebar.divider()
    
    # Features
    st.sidebar.subheader("🚀 Features")
    enable_imagegen = st.sidebar.checkbox("🖼️ Image Generation")
    st.session_state.enable_web_search = st.sidebar.checkbox("🌐 Web Search")
    
    image_size = "768x768"
    if enable_imagegen:
        image_size = st.sidebar.selectbox("Image Size", ["512x512", "768x768", "1024x1024"], index=1)
    
    st.sidebar.divider()
    
    # Chat History
    st.sidebar.subheader("💬 Chats")
    
    col1, col2, col3 = st.sidebar.columns(3)
    show_pinned = col1.checkbox("📌", help="Pinned")
    show_favorites = col2.checkbox("⭐", help="Favorites")
    
    sessions = get_sessions(
        limit=30,
        search=search_query if search_query else None,
        pinned_only=show_pinned,
        favorites_only=show_favorites
    )
    
    for session in sessions:
        prefix = ""
        if session["is_pinned"]:
            prefix += "📌"
        if session["is_favorite"]:
            prefix += "⭐"
        
        col1, col2, col3 = st.sidebar.columns([5, 1, 1])
        
        title_display = f"{prefix}{session['title'][:15]}" if prefix else session['title'][:18]
        if col1.button(title_display, key=f"open_{session['id']}", use_container_width=True):
            st.session_state.sid = session["id"]
            st.session_state.msgs = get_messages(session["id"])
            if st.session_state.msgs:
                last_ai = [m for m in st.session_state.msgs if m["role"] == "assistant"]
                if last_ai:
                    st.session_state.last = last_ai[-1]["content"]
            st.rerun()
        
        if col2.button("📌" if not session["is_pinned"] else "✓", key=f"pin_{session['id']}", help="Pin"):
            update_session(session["id"], is_pinned=0 if session["is_pinned"] else 1)
            st.rerun()
        
        if col3.button("🗑", key=f"del_{session['id']}", help="Delete"):
            delete_session(session["id"])
            if st.session_state.sid == session["id"]:
                st.session_state.sid = None
                st.session_state.msgs = []
            st.rerun()
    
    st.sidebar.divider()
    
    # Quick Access
    col1, col2 = st.sidebar.columns(2)
    if col1.button("📊 Stats", use_container_width=True):
        st.session_state.current_tab = "stats"
        st.rerun()
    if col2.button("📝 Notes", use_container_width=True):
        st.session_state.current_tab = "notes"
        st.rerun()
    
    col1, col2 = st.sidebar.columns(2)
    if col1.button("⏰ Remind", use_container_width=True):
        st.session_state.current_tab = "reminders"
        st.rerun()
    if col2.button("🧠 Memory", use_container_width=True):
        st.session_state.current_tab = "memory"
        st.rerun()
    
    st.sidebar.divider()
    
    # Profile
    with st.sidebar.expander(f"👤 Profile"):
        new_name = st.text_input("Display Name", value=st.session_state.display_name)
        if new_name != st.session_state.display_name:
            st.session_state.display_name = new_name
        
        st.markdown("**Avatar:**")
        avatars = ["👤", "👨", "👩", "🧑", "👨‍💻", "👩‍💻", "🤖", "👽", "🦊", "🐱", "🐶", "🦁"]
        cols = st.columns(4)
        for idx, av in enumerate(avatars):
            if cols[idx % 4].button(av, key=f"av_{idx}"):
                st.session_state.avatar = av
                st.rerun()
    
    st.sidebar.caption(f"💻 {SYSTEM_OS} • v{VERSION}")
    
    return {
        "context_size": context_size,
        "max_pairs": max_pairs,
        "enable_tts": enable_tts,
        "enable_stt": enable_stt,
        "tts_voice": tts_voice,
        "enable_imagegen": enable_imagegen,
        "image_size": image_size,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# STATISTICS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_statistics_page(theme: Dict):
    """Render statistics page."""
    st.title("📊 Statistics")
    
    if st.button("← Back to Chat"):
        st.session_state.current_tab = "chat"
        st.rerun()
    
    st.divider()
    
    stats = get_statistics(days=30)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['messages_sent']}</div>
            <div class="metric-label">Messages Sent</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['messages_received']}</div>
            <div class="metric-label">AI Responses</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['images_generated']}</div>
            <div class="metric-label">Images Created</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['total_sessions']}</div>
            <div class="metric-label">Total Chats</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Activity")
        st.metric("Active Days (30d)", stats["active_days"])
        st.metric("Files Uploaded", stats["files_uploaded"])
    
    with col2:
        st.subheader("⏱️ Performance")
        st.metric("Avg Response Time", f"{stats['avg_response_time']:.2f}s")
        st.metric("Total AI Time", f"{stats['total_response_time']:.1f}s")


# ═══════════════════════════════════════════════════════════════════════════════
# NOTES PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_notes_page(theme: Dict):
    """Render notes page."""
    st.title("📝 Notes")
    
    if st.button("← Back to Chat"):
        st.session_state.current_tab = "chat"
        st.rerun()
    
    st.divider()
    
    # Create note
    with st.expander("➕ New Note", expanded=False):
        note_title = st.text_input("Title", placeholder="Note title...", key="note_title")
        note_content = st.text_area("Content", placeholder="Write here...", height=150, key="note_content")
        note_color = st.color_picker("Color", "#6366f1", key="note_color")
        
        if st.button("💾 Save Note", use_container_width=True, type="primary"):
            if note_title:
                create_note(note_title, note_content, color=note_color)
                st.success("Note saved!")
                st.rerun()
            else:
                st.warning("Title required")
    
    st.divider()
    
    # Display notes
    notes = get_notes()
    
    if notes:
        cols = st.columns(3)
        for idx, note in enumerate(notes):
            with cols[idx % 3]:
                st.markdown(f"""
                <div class="note-card" style="border-left: 4px solid {note['color']};">
                    <h4>{'📌 ' if note['is_pinned'] else ''}{note['title']}</h4>
                    <p style="color: {theme['text']}99;">{note['content'][:100]}{'...' if len(note['content']) > 100 else ''}</p>
                    <small style="color: {theme['text']}66;">{note['updated'][:10] if note['updated'] else ''}</small>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                if col1.button("📌", key=f"pin_n_{note['id']}"):
                    update_note(note['id'], is_pinned=0 if note['is_pinned'] else 1)
                    st.rerun()
                if col3.button("🗑", key=f"del_n_{note['id']}"):
                    delete_note(note['id'])
                    st.rerun()
    else:
        st.info("No notes yet. Create one above!")


# ═══════════════════════════════════════════════════════════════════════════════
# REMINDERS PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_reminders_page(theme: Dict):
    """Render reminders page."""
    st.title("⏰ Reminders")
    
    if st.button("← Back to Chat"):
        st.session_state.current_tab = "chat"
        st.rerun()
    
    st.divider()
    
    # Create reminder
    with st.expander("➕ New Reminder", expanded=False):
        rem_title = st.text_input("Title", placeholder="Reminder...", key="rem_title")
        rem_desc = st.text_area("Description", placeholder="Details...", key="rem_desc", height=80)
        
        col1, col2 = st.columns(2)
        with col1:
            rem_date = st.date_input("Date", key="rem_date")
        with col2:
            rem_time = st.time_input("Time", key="rem_time")
        
        rem_priority = st.selectbox("Priority", ["low", "medium", "high"], index=1, key="rem_priority")
        
        if st.button("➕ Add Reminder", use_container_width=True, type="primary"):
            if rem_title:
                due = datetime.combine(rem_date, rem_time).isoformat()
                create_reminder(rem_title, rem_desc, due, rem_priority)
                st.success("Reminder added!")
                st.rerun()
            else:
                st.warning("Title required")
    
    st.divider()
    
    show_completed = st.checkbox("Show completed")
    reminders = get_reminders(include_completed=show_completed)
    
    priority_colors = {"high": "#ef4444", "medium": "#f59e0b", "low": "#22c55e"}
    
    for rem in reminders:
        color = priority_colors.get(rem["priority"], "#6b7280")
        is_overdue = rem["due_date"] and datetime.fromisoformat(rem["due_date"]) < datetime.now() and not rem["is_completed"]
        
        st.markdown(f"""
        <div class="reminder-card" style="border-left: 4px solid {color}; opacity: {'0.6' if rem['is_completed'] else '1'};">
            <div style="display: flex; justify-content: space-between;">
                <h4>{'✅ ' if rem['is_completed'] else ''}{'⚠️ ' if is_overdue else ''}{rem['title']}</h4>
                <span style="color: {color}; text-transform: uppercase; font-size: 12px;">{rem['priority']}</span>
            </div>
            <p style="color: {theme['text']}99;">{rem['description']}</p>
            <small style="color: {theme['text']}66;">Due: {rem['due_date'][:16] if rem['due_date'] else 'No date'}</small>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 4])
        if col1.button("✅" if not rem['is_completed'] else "↩️", key=f"done_{rem['id']}"):
            update_reminder(rem['id'], is_completed=0 if rem['is_completed'] else 1)
            st.rerun()
        if col2.button("🗑", key=f"del_r_{rem['id']}"):
            delete_reminder(rem['id'])
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_memory_page(theme: Dict):
    """Render memory bank page."""
    st.title("🧠 Memory Bank")
    
    if st.button("← Back to Chat"):
        st.session_state.current_tab = "chat"
        st.rerun()
    
    st.divider()
    
    # Add memory
    with st.expander("➕ Add Memory", expanded=False):
        mem_key = st.text_input("Key", placeholder="e.g., name, job", key="mem_key")
        mem_value = st.text_input("Value", placeholder="e.g., John, Developer", key="mem_value")
        mem_cat = st.selectbox("Category", ["general", "personal", "work", "preferences"], key="mem_cat")
        
        if st.button("💾 Save", use_container_width=True, type="primary"):
            if mem_key and mem_value:
                add_memory(mem_key, mem_value, mem_cat)
                st.success("Memory saved!")
                st.rerun()
            else:
                st.warning("Key and value required")
    
    st.divider()
    
    memories = get_memories()
    
    if memories:
        # Group by category
        categories = {}
        for mem in memories:
            cat = mem["category"] or "general"
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(mem)
        
        for category, mems in categories.items():
            st.subheader(f"📁 {category.title()}")
            for mem in mems:
                col1, col2 = st.columns([5, 1])
                col1.markdown(f"**{mem['key']}**: {mem['value']}")
                if col2.button("🗑", key=f"del_m_{mem['id']}"):
                    delete_memory(mem['id'])
                    st.rerun()
    else:
        st.info("No memories stored. Add some above!")
    
    st.divider()
    st.caption("💡 Memories are included in AI context to personalize responses.")


# ═══════════════════════════════════════════════════════════════════════════════
# CHAT PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_chat_page(theme: Dict, settings: Dict):
    """Render main chat page."""
    
    personalities = get_all_personalities()
    current_pers = personalities.get(st.session_state.pers, DEFAULT_PERSONALITIES["friendly"])
    
    # Header
    st.markdown(f"""
    <div style="margin-bottom: 20px;">
        <h1 style="margin: 0;">⚛️ Antimatter AI</h1>
        <p style="color: {theme['text']}88; margin: 5px 0;">
            {current_pers['name']} • "{TAGLINE}"
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Top buttons
    col1, col2, col3, col4 = st.columns([2, 2, 2, 2])
    
    with col1:
        if st.button("✨ New Chat", use_container_width=True):
            st.session_state.sid = new_session(personality=st.session_state.pers)
            st.session_state.msgs = []
            st.session_state.last = ""
            st.rerun()
    
    # Create session if needed
    if st.session_state.sid is None:
        st.session_state.sid = new_session(personality=st.session_state.pers)
    
    # Session controls
    sessions = get_sessions()
    current_session = next((s for s in sessions if s["id"] == st.session_state.sid), None)
    
    if current_session:
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            fav_label = "⭐✓" if current_session.get("is_favorite") else "⭐"
            if st.button(fav_label, help="Favorite", use_container_width=True):
                update_session(st.session_state.sid, is_favorite=0 if current_session.get("is_favorite") else 1)
                st.rerun()
        
        with col2:
            pin_label = "📌✓" if current_session.get("is_pinned") else "📌"
            if st.button(pin_label, help="Pin", use_container_width=True):
                update_session(st.session_state.sid, is_pinned=0 if current_session.get("is_pinned") else 1)
                st.rerun()
        
        with col3:
            if st.button("🔗 Share", use_container_width=True):
                share_id = generate_share_link(st.session_state.sid)
                st.success(f"Share ID: {share_id}")
        
        with col4:
            export_fmt = st.selectbox("Export", ["MD", "JSON", "TXT"], label_visibility="collapsed", key="exp_fmt")
        
        with col5:
            if st.button("💾 Export", use_container_width=True):
                title = current_session.get("title", "Chat")
                if export_fmt == "MD":
                    content = export_chat_markdown(st.session_state.sid, title)
                    st.download_button("📥 Download", content, f"{title}.md", "text/markdown")
                elif export_fmt == "JSON":
                    content = export_chat_json(st.session_state.sid, title)
                    st.download_button("📥 Download", content, f"{title}.json", "application/json")
                else:
                    content = export_chat_txt(st.session_state.sid, title)
                    st.download_button("📥 Download", content, f"{title}.txt", "text/plain")
    
    st.divider()
    
    # TTS controls
    if settings["enable_tts"] and st.session_state.last:
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.button("🔊 Speak Last Response", use_container_width=True):
                speak(st.session_state.last, settings["tts_voice"], current_pers.get("rate", 150))
        with col2:
            if st.button("🛑 Stop", use_container_width=True):
                stop_speaking()
    
    # STT
    if settings["enable_stt"] and STT_OK:
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button("🎤 Record Voice", use_container_width=True):
                with st.spinner("🎤 Listening..."):
                    text, err = record_voice()
                if text:
                    st.session_state.voice_text = text
                    st.success(f"Heard: \"{text}\"")
                elif err:
                    st.warning(err)
        with col2:
            if st.session_state.voice_text and st.button("❌"):
                st.session_state.voice_text = ""
                st.rerun()
    
    # Web Search
    if st.session_state.enable_web_search:
        with st.expander("🌐 Web Search", expanded=False):
            search_q = st.text_input("Search:", placeholder="Search the web...", key="web_search_input")
            if st.button("🔍 Search", use_container_width=True) and search_q:
                with st.spinner("Searching..."):
                    results = web_search(search_q)
                    save_web_search(st.session_state.sid, search_q, results)
                
                for r in results:
                    st.markdown(f"**[{r['title']}]({r['url']})**\n{r['snippet']}")
                
                if st.button("📥 Add to chat"):
                    text = "\n".join([f"**{r['title']}**\n{r['snippet']}" for r in results])
                    msg = f"[Web search: {search_q}]\n\n{text}"
                    st.session_state.msgs.append({"role": "user", "content": msg})
                    save_message(st.session_state.sid, "user", msg)
                    st.rerun()
    
    # Image Generation
    if settings["enable_imagegen"]:
        with st.expander("🎨 Generate Image", expanded=False):
            img_prompt = st.text_input("Describe:", placeholder="A futuristic city...", key="img_input")
            if st.button("🎨 Generate", use_container_width=True, type="primary") and img_prompt:
                with st.spinner("🎨 Generating..."):
                    w, h = map(int, settings["image_size"].split("x"))
                    img_bytes, err = generate_image(img_prompt, w, h)
                
                if img_bytes:
                    save_generated_image(img_bytes, img_prompt, st.session_state.sid)
                    st.image(img_bytes, caption=img_prompt, use_container_width=True)
                    st.download_button("📥 Download", img_bytes, "image.png", "image/png")
                elif err:
                    st.error(err)
    
    # File Upload
    with st.expander("📎 Upload File"):
        uploaded = st.file_uploader(
            "PDF, DOCX, TXT, Code files",
            type=["pdf", "docx", "txt", "md", "py", "js", "ts", "html", "css", "json"]
        )
        if uploaded:
            text, ftype = extract_text(uploaded.name, uploaded.getvalue())
            if text:
                st.success(f"Extracted from {uploaded.name}")
                with st.expander("Preview"):
                    st.text(text[:1000])
                if st.button("📥 Add to chat"):
                    save_upload(st.session_state.sid, uploaded.name, text, ftype)
                    msg = f"[File: {uploaded.name}]\n\n{text[:5000]}"
                    st.session_state.msgs.append({"role": "user", "content": msg})
                    save_message(st.session_state.sid, "user", msg)
                    st.rerun()
            else:
                st.warning(f"Could not extract ({ftype})")
    
    st.divider()
    
    # Display messages
    for idx, msg in enumerate(st.session_state.msgs):
        avatar = "🧑‍💻" if msg["role"] == "user" else "⚛️"
        
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            
            # Message actions
            col1, col2, col3, col4 = st.columns([1, 1, 1, 5])
            
            with col1:
                if st.button("📋", key=f"copy_{idx}", help="Copy"):
                    st.toast("📋 Copied!")
            
            if msg["role"] == "assistant":
                with col2:
                    if st.button("🔄", key=f"regen_{idx}", help="Regenerate"):
                        # Delete this and following messages
                        delete_messages_after(st.session_state.sid, msg["id"])
                        st.session_state.msgs = st.session_state.msgs[:idx]
                        st.rerun()
                
                # Truth meter
                if st.session_state.show_truth_meter:
                    conf = calculate_confidence(msg["content"])
                    render_truth_meter(conf, theme)
                
                # Mood
                if st.session_state.show_mood_tracker:
                    mood = analyze_mood(msg["content"])
                    st.markdown(f"""
                    <span class="mood-badge" style="background: {mood['color']}22; color: {mood['color']};">
                        {mood['emoji']} {mood['mood']}
                    </span>
                    """, unsafe_allow_html=True)
                
                # Response time
                if st.session_state.show_response_time and msg.get("response_time"):
                    st.markdown(f"""
                    <span class="response-time">⏱️ {msg['response_time']:.2f}s</span>
                    """, unsafe_allow_html=True)
    
    # Chat input
    prompt = st.session_state.voice_text if st.session_state.voice_text else st.chat_input("Message Antimatter...")
    
    if prompt:
        if st.session_state.voice_text:
            st.session_state.voice_text = ""
        
        # Update title if first message
        if not st.session_state.msgs:
            update_session(st.session_state.sid, title=prompt[:40])
        
        # Add user message
        st.session_state.msgs.append({"role": "user", "content": prompt})
        save_message(st.session_state.sid, "user", prompt)
        update_statistics(messages_sent=1)
        
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(prompt)
        
        # Build system prompt
        sys_prompt = current_pers["prompt"]
        sys_prompt += "\n\nBe concise and helpful. If unsure, say so."
        
        # Add memories
        memories = get_memories()
        if memories:
            mem_text = "\n".join(f"- {m['key']}: {m['value']}" for m in memories)
            sys_prompt += f"\n\nUser information:\n{mem_text}"
        
        # Build messages
        model_msgs = [{"role": "system", "content": sys_prompt}]
        model_msgs += [{"role": m["role"], "content": m["content"]} 
                       for m in st.session_state.msgs[-(settings["max_pairs"] * 2):]]
        
        st.session_state.stop_ai = False
        
        # Generate
        with st.chat_message("assistant", avatar="⚛️"):
            col1, col2 = st.columns([6, 1])
            
            with col2:
                if st.button("⏹️", key="stop_gen", help="Stop"):
                    stop_ai_generation()
            
            with col1:
                response_box = st.empty()
            
            full_response = ""
            start_time = time.time()
            
            for chunk in chat_stream(model_msgs, settings["context_size"], st.session_state.model):
                full_response += chunk
                response_box.markdown(full_response + "▌")
                
                if "[Response stopped" in full_response:
                    break
            
            response_time = time.time() - start_time
            response_box.markdown(full_response)
            
            # Confidence
            conf_data = calculate_confidence(full_response)
            mood_data = analyze_mood(full_response)
            
            if st.session_state.show_truth_meter:
                render_truth_meter(conf_data, theme)
            
            if st.session_state.show_mood_tracker:
                st.markdown(f"""
                <span class="mood-badge" style="background: {mood_data['color']}22; color: {mood_data['color']};">
                    {mood_data['emoji']} {mood_data['mood']}
                </span>
                """, unsafe_allow_html=True)
            
            if st.session_state.show_response_time:
                st.markdown(f"""
                <span class="response-time">⏱️ {response_time:.2f}s</span>
                """, unsafe_allow_html=True)
        
        # Save
        st.session_state.msgs.append({
            "role": "assistant",
            "content": full_response,
            "confidence": conf_data["score"],
            "mood": mood_data["mood"],
            "response_time": response_time
        })
        st.session_state.last = full_response
        
        save_message(st.session_state.sid, "assistant", full_response, 
                     conf_data["score"], mood_data["mood"], response_time)
        update_statistics(messages_received=1, total_response_time=response_time)
        
        # Auto-read
        if st.session_state.auto_read and settings["enable_tts"]:
            speak(full_response, settings["tts_voice"], current_pers.get("rate", 150))
        
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main application."""
    
    # Apply theme
    theme = apply_theme(st.session_state.theme)
    
    # Sidebar
    settings = render_sidebar(theme)
    
    if settings is None:
        st.error("⚠️ Please start Ollama and refresh.")
        st.code("ollama serve")
        return
    
    # Route pages
    tab = st.session_state.current_tab
    
    if tab == "stats":
        render_statistics_page(theme)
    elif tab == "notes":
        render_notes_page(theme)
    elif tab == "reminders":
        render_reminders_page(theme)
    elif tab == "memory":
        render_memory_page(theme)
    else:
        render_chat_page(theme, settings)
    
    # Footer
    st.divider()
    st.caption(f"⚛️ {APP_NAME} v{VERSION} • {ORG} • Powered by Ollama & Pollinations.ai")


# Run
if __name__ == "__main__":
    main()