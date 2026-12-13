import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "guru_memory.sqlite3"
LOCAL_OWNER = "local"

def _db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with _db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS chat(
            id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT NOT NULL,
            content TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            owner_id TEXT NOT NULL DEFAULT 'local')""")
        c.execute("""CREATE TABLE IF NOT EXISTS notes(
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
            body TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            owner_id TEXT NOT NULL DEFAULT 'local')""")
        c.execute("""CREATE TABLE IF NOT EXISTS app_sessions(
            owner_id TEXT PRIMARY KEY,
            last_seen TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        for table in ("chat", "notes"):
            columns = {row[1] for row in c.execute(f"PRAGMA table_info({table})")}
            if "owner_id" not in columns:
                c.execute(f"ALTER TABLE {table} ADD COLUMN owner_id TEXT NOT NULL DEFAULT 'local'")
        c.execute("CREATE INDEX IF NOT EXISTS chat_owner_id_id ON chat(owner_id, id)")
        c.execute("CREATE INDEX IF NOT EXISTS notes_owner_id_id ON notes(owner_id, id)")

def touch_public_session(owner_id):
    """Track anonymous public sessions and remove data after seven inactive days."""
    if not owner_id or owner_id == LOCAL_OWNER:
        return
    with _db() as c:
        stale = "owner_id IN (SELECT owner_id FROM app_sessions WHERE last_seen < datetime('now', '-7 days'))"
        c.execute(f"DELETE FROM chat WHERE {stale}")
        c.execute(f"DELETE FROM notes WHERE {stale}")
        c.execute(f"DELETE FROM app_sessions WHERE last_seen < datetime('now', '-7 days')")
        c.execute("""INSERT INTO app_sessions(owner_id, last_seen) VALUES(?, CURRENT_TIMESTAMP)
                     ON CONFLICT(owner_id) DO UPDATE SET last_seen=CURRENT_TIMESTAMP""", (owner_id,))

def add_chat(role, content, owner_id=LOCAL_OWNER):
    with _db() as c:
        c.execute("INSERT INTO chat(role,content,owner_id) VALUES(?,?,?)", (role, content, owner_id))

def history(limit=30, owner_id=LOCAL_OWNER):
    with _db() as c:
        rows = c.execute("SELECT role,content FROM chat WHERE owner_id=? ORDER BY id DESC LIMIT ?",
                         (owner_id, limit)).fetchall()
    return list(reversed([dict(x) for x in rows]))

def clear_history(owner_id=LOCAL_OWNER):
    with _db() as c:
        c.execute("DELETE FROM chat WHERE owner_id=?", (owner_id,))

def add_note(title, body, owner_id=LOCAL_OWNER):
    with _db() as c:
        cur = c.execute("INSERT INTO notes(title,body,owner_id) VALUES(?,?,?)",
                        (title[:120], body[:10000], owner_id))
        return cur.lastrowid

def notes(owner_id=LOCAL_OWNER):
    with _db() as c:
        rows = c.execute("SELECT id,title,body,created_at FROM notes WHERE owner_id=? ORDER BY id DESC LIMIT 50",
                         (owner_id,)).fetchall()
    return [dict(x) for x in rows]

def clear_notes(owner_id=LOCAL_OWNER):
    with _db() as c:
        c.execute("DELETE FROM notes WHERE owner_id=?", (owner_id,))
