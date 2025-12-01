import mysql.connector
from mysql.connector import errorcode

# === CRITICAL: ENTER YOUR REAL MYSQL CREDENTIALS BELOW ===
# The error "Invalid username or password" means these values are incorrect.
DB_CONFIG = {
    'user': 'python_app', 
    'password': '0608',
    'host': '127.0.0.1',
    'database': 'fake_job_portal' 
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Database Connection Error: Invalid username or password.")
        elif err.errno == errorcode.ER_BAD_DB_ERROR:
            print(f"Database Connection Error: Database '{DB_CONFIG['database']}' does not exist.")
        else:
            print(f"Database Connection Error: {err}")
        return None

def initialize_database():
    return True

if __name__ == '__main__':
    print("Testing database connection...")
    test_conn = get_db_connection()
    if test_conn:
        print("Success: Database connection established.")
        test_conn.close()
    else:
        print("Failure: Could not connect to the database. Check credentials above.")
