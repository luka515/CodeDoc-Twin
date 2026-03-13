import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / 'data' / 'codedoc.db'

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bindings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id TEXT NOT NULL UNIQUE,
            file_path TEXT NOT NULL,
            start_line INTEGER NOT NULL,
            end_line INTEGER NOT NULL,
            last_code_sync DATETIME NOT NULL,
            last_doc_sync DATETIME NOT NULL,
            comment_hash TEXT NOT NULL,
            doc_hash TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_doc_id ON bindings(doc_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_file_path ON bindings(file_path)')
    
    conn.commit()
    conn.close()

def compute_hash(content):
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def get_binding_by_doc_id(doc_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM bindings WHERE doc_id = ?', (doc_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_bindings():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM bindings ORDER BY created_at DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def create_binding(doc_id, file_path, start_line, end_line, comment_content, doc_content):
    now = datetime.now().isoformat()
    comment_hash = compute_hash(comment_content)
    doc_hash = compute_hash(doc_content)
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO bindings 
            (doc_id, file_path, start_line, end_line, last_code_sync, last_doc_sync, comment_hash, doc_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (doc_id, file_path, start_line, end_line, now, now, comment_hash, doc_hash))
        conn.commit()
        binding_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        return None
    
    conn.close()
    return get_binding_by_doc_id(doc_id)

def update_binding(doc_id, start_line=None, end_line=None, comment_content=None, doc_content=None):
    now = datetime.now().isoformat()
    conn = get_db()
    cursor = conn.cursor()
    
    updates = []
    params = []
    
    if start_line is not None:
        updates.append('start_line = ?')
        params.append(start_line)
    if end_line is not None:
        updates.append('end_line = ?')
        params.append(end_line)
    if comment_content is not None:
        updates.append('comment_hash = ?')
        updates.append('last_code_sync = ?')
        params.append(compute_hash(comment_content))
        params.append(now)
    if doc_content is not None:
        updates.append('doc_hash = ?')
        updates.append('last_doc_sync = ?')
        params.append(compute_hash(doc_content))
        params.append(now)
    
    updates.append('updated_at = ?')
    params.append(now)
    params.append(doc_id)
    
    if updates:
        cursor.execute(f'''
            UPDATE bindings 
            SET {', '.join(updates)}
            WHERE doc_id = ?
        ''', params)
        conn.commit()
    
    conn.close()
    return get_binding_by_doc_id(doc_id)

def delete_binding(doc_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM bindings WHERE doc_id = ?', (doc_id,))
    conn.commit()
    conn.close()
    return cursor.rowcount > 0
