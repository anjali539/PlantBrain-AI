import sqlite3
from datetime import datetime

def create_database():

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        file_name TEXT,
                   
        document_text TEXT,

        upload_date TEXT,

        status TEXT

    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS entities(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    document_id INTEGER,

    entity_type TEXT,

    entity_value TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS compliance(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    document_id INTEGER,

    issue TEXT,

    severity TEXT
    )
    """)
    conn.commit()

    conn.close()

def save_document(file_name, document_text):

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents(file_name, document_text, upload_date, status)
        VALUES (?, ?, ?, ?)
    """, (
        file_name,
        document_text,
        datetime.now().strftime("%d-%m-%Y %H:%M"),
        "Uploaded"
    ))

    conn.commit()

    document_id = cursor.lastrowid

    conn.close()

    return document_id

def get_documents():

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM documents
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows

def get_document_count():

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM documents")

    count = cursor.fetchone()[0]

    conn.close()

    return count

def save_entity(document_id, entity_type, entity_value):

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO entities(document_id, entity_type, entity_value)
        VALUES (?, ?, ?)
    """, (document_id, entity_type, entity_value))

    conn.commit()
    conn.close()


def get_equipment_count():

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM entities
        WHERE entity_type='Equipment'
    """)

    count = cursor.fetchone()[0]

    conn.close()

    return count

def get_entities():

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT entity_type, entity_value, document_id
        FROM entities
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows

def save_compliance(document_id, issue, severity):

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO compliance(document_id, issue, severity)
        VALUES (?, ?, ?)
    """, (document_id, issue, severity))

    conn.commit()
    conn.close()

def get_compliance_count():

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM compliance")

    count = cursor.fetchone()[0]

    conn.close()

    return count

def get_compliance():

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT issue, severity
        FROM compliance
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows

def delete_document(document_id):

    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT file_name FROM documents WHERE id=?",
        (document_id,)
    )

    row = cursor.fetchone()

    if row:
        file_name = row[0]

        cursor.execute(
            "DELETE FROM documents WHERE id=?",
            (document_id,)
        )

        cursor.execute(
            "DELETE FROM entities WHERE document_id=?",
            (document_id,)
        )

        cursor.execute(
            "DELETE FROM compliance WHERE document_id=?",
            (document_id,)
        )

        conn.commit()

    conn.close()

    return file_name
 
def get_failure_history():
    conn = sqlite3.connect("database/plantbrain.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT entity_value, COUNT(*)
    FROM entities
    WHERE entity_type='Equipment'
    GROUP BY entity_value
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_all_documents_text():

    conn=sqlite3.connect("database/plantbrain.db")

    cursor=conn.cursor()

    cursor.execute("SELECT document_text FROM documents")

    rows=cursor.fetchall()

    conn.close()
    text = ""
    for row in rows:
        if row[0]:
            text += row[0] + "\n\n"
    

    return text

def get_document_names():

    import sqlite3

    conn = sqlite3.connect("database/plantbrain.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT file_name
        FROM documents
        ORDER BY id DESC
    """)

    docs = [row[0] for row in cursor.fetchall()]

    conn.close()

    return docs
