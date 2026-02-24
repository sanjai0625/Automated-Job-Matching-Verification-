"""
Add missing external_source and external_job_id columns to job_listings table
"""
import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'web_app', 'dev.db')
if not os.path.exists(db_path):
    db_path = 'dev.db'

if os.path.exists(db_path):
    print(f"Updating database at: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        # Check if external_source column already exists
        cursor.execute("PRAGMA table_info(job_listings)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'external_source' not in columns:
            print("Adding external_source column...")
            cursor.execute("ALTER TABLE job_listings ADD COLUMN external_source VARCHAR(50)")
            print("✅ external_source column added")
        else:
            print("✅ external_source column already exists")
        
        if 'external_job_id' not in columns:
            print("Adding external_job_id column...")
            cursor.execute("ALTER TABLE job_listings ADD COLUMN external_job_id VARCHAR(255)")
            print("✅ external_job_id column added")
        else:
            print("✅ external_job_id column already exists")
        
        conn.commit()
        print("\n✅ Database migration completed successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()
else:
    print("Could not find dev.db")
