
import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'web_app', 'dev.db')
if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    # Try the root directory or search for it
    db_path = 'dev.db'

if os.path.exists(db_path):
    print(f"Checking database at: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        print("Columns in users table:")
        found = False
        for col in columns:
            print(col)
            if col[1] == 'user_purpose':
                found = True
        
        if found:
            print("\nSUCCESS: 'user_purpose' column exists.")
        else:
            print("\nFAILURE: 'user_purpose' column MISSING.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()
else:
    print("Could not find dev.db")
