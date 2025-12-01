import mysql.connector
from mysql.connector import errorcode
import os
import random
import datetime

# --- Database Connection Configuration ---
# Use environment variables for production, or fallback to sensible development defaults
# 🚨 FIXED DATABASE NAME: Using 'fake_job_portal' to match your SQL schema.
DB_NAME = os.environ.get('MYSQL_DATABASE', 'fake_job_portal'
)
DB_USER = os.environ.get('MYSQL_USER', 'python_app')
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', '0608')
DB_HOST = os.environ.get('MYSQL_HOST', '127.0.0.1')
DB_PORT = os.environ.get('MYSQL_PORT', '3306')

# Global connection pool/object placeholder
cnx = None

def get_connection():
    """Establishes and returns a database connection."""
    global cnx
    # Check if a connection exists and is still open
    if cnx is not None and cnx.is_connected():
        return cnx
    
    try:
        # Connect to MySQL using the defined credentials
        cnx = mysql.connector.connect(
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            auth_plugin='mysql_native_password' # Use this for compatibility
        )
        print("Database connection established successfully.")
        return cnx
    except mysql.connector.Error as err:
        print(f"Database Error: Failed to connect to MySQL: {err}")
        return None

def run_query(query, params=None, fetch_one=False, commit=False):
    """
    Executes a database query with optional parameters.
    Returns results (list of dicts) for SELECT, or True/None for DML operations.
    """
    conn = get_connection()
    if conn is None:
        return None

    # Use dictionary=True for column name access
    cursor = conn.cursor(dictionary=True)
    result = None
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
            result = True
        elif fetch_one:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
    except mysql.connector.Error as err:
        print(f"Database Error in run_query: {err}")
        # Rollback if an error occurred during a potential transaction
        if commit and conn.is_connected():
            conn.rollback()
        result = None
    finally:
        cursor.close()
    return result

def initialize_database():
    """
    Ensures the necessary tables exist and populates dummy data if tables are empty.
    NOTE: This logic is designed to work with the singular 'company' and 'review' table names.
    """
    
    # 1. Connect without specifying the database name first to create it if it doesn't exist
    temp_conn = None
    try:
        temp_conn = mysql.connector.connect(
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            auth_plugin='mysql_native_password'
        )
        temp_cursor = temp_conn.cursor()
        temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
        temp_cursor.close()
        temp_conn.close()
        print(f"Database {DB_NAME} ensured.")

    except mysql.connector.Error as err:
        print(f"Error initializing database: {err}")
        if temp_conn and temp_conn.is_connected():
            temp_conn.close()
        return

    # 2. Connect with the database specified to create tables
    conn = get_connection()
    if conn is None:
        return

    cursor = conn.cursor()

    # COMPANY Table Schema
    COMPANY_TABLE = """
    CREATE TABLE IF NOT EXISTS company (
        company_id INT AUTO_INCREMENT PRIMARY KEY,
        company_name VARCHAR(255) NOT NULL UNIQUE,
        industry VARCHAR(100),
        city VARCHAR(100),
        state VARCHAR(100),
        country VARCHAR(100),
        description TEXT
    )
    """

    # REVIEW Table Schema 
    REVIEW_TABLE = """
    CREATE TABLE IF NOT EXISTS review (
        review_id INT AUTO_INCREMENT PRIMARY KEY,
        company_id INT NOT NULL,
        user_id VARCHAR(255),
        review_title VARCHAR(255),
        review_text TEXT NOT NULL,
        rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
        reviewer_name VARCHAR(255),
        reviewer_email VARCHAR(255),
        reviewer_mobile VARCHAR(20),
        ip_address VARCHAR(45),
        device_info TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES company(company_id)
    )
    """
    
    try:
        cursor.execute(COMPANY_TABLE)
        cursor.execute(REVIEW_TABLE)
        conn.commit()
        print("Tables ensured (company, review).")
        
        # --- Populate with some dummy data if empty ---
        cursor.execute("SELECT COUNT(*) FROM company")
        if cursor.fetchone()[0] == 0:
            print("Populating dummy company data...")
            companies = [
                ("Tech Innovators Inc.", "Technology", "San Francisco", "CA", "USA", "A leading software development firm."),
                ("Global Logistics Co.", "Supply Chain", "New York", "NY", "USA", "Worldwide shipping and logistics."),
                ("Creative Marketing Hub", "Marketing", "London", "", "UK", "Boutique digital marketing agency.")
            ]
            insert_query = "INSERT INTO company (company_name, industry, city, state, country, description) VALUES (%s, %s, %s, %s, %s, %s)"
            cursor.executemany(insert_query, companies)
            conn.commit()
            print("Dummy company data populated.")

            # Add dummy reviews for Company 1 (Tech Innovators)
            cursor.execute("SELECT company_id FROM company WHERE company_name = 'Tech Innovators Inc.'")
            company1_id = cursor.fetchone()[0]
            
            reviews = [
                (company1_id, 'user_a', 'Great Place to Work', 'Excellent culture and supportive teams.', 5, 'Alice', 'alice@example.com', '555-1234', '192.168.1.1', 'Desktop'),
                (company1_id, 'user_b', 'Good starting point', 'Decent salary but long hours.', 3, 'Bob', 'bob@example.com', '555-5678', '192.168.1.2', 'Mobile')
            ]
            insert_review_query = """
            INSERT INTO review (company_id, user_id, review_title, review_text, rating, reviewer_name, reviewer_email, reviewer_mobile, ip_address, device_info) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.executemany(insert_review_query, reviews)
            conn.commit()
            print("Dummy review data populated.")

    except mysql.connector.Error as err:
        print(f"Error creating tables or populating data: {err}")
    finally:
        cursor.close()


# --- Business Logic Functions ---

def get_all_companies():
    """
    Fetches all companies and calculates average rating and total review count.
    """
    query = """
    SELECT 
        c.*, 
        ROUND(AVG(r.rating), 1) AS avg_rating,
        COUNT(r.review_id) AS total_reviews
    FROM 
        company c
    LEFT JOIN 
        review r ON c.company_id = r.company_id
    GROUP BY 
        c.company_id
    """
    return run_query(query)

def get_company_details(company_id):
    """
    Fetches details for a single company.
    """
    query = "SELECT * FROM company WHERE company_id = %s"
    return run_query(query, (company_id,), fetch_one=True)

def get_company_reviews(company_id):
    """
    Fetches all reviews for a specific company.
    """
    query = """
    SELECT 
        r.review_id, 
        r.review_title, 
        r.review_text,
        r.rating, 
        r.reviewer_name,
        DATE_FORMAT(r.created_at, '%Y-%m-%d') AS date_posted
    FROM 
        review r
    WHERE 
        r.company_id = %s
    ORDER BY 
        r.created_at DESC
    """
    return run_query(query, (company_id,))

def submit_review(company_id, user_id, title, comment, rating, reviewer_name, reviewer_email, reviewer_mobile, ip_address, device_info):
    """
    Inserts a new review into the database.
    (Note: The 'comment' argument maps to the 'review_text' column in the database)
    """
    query = """
    INSERT INTO review 
    (company_id, user_id, review_title, review_text, rating, reviewer_name, reviewer_email, reviewer_mobile, ip_address, device_info) 
    VALUES 
    (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (company_id, user_id, title, comment, rating, reviewer_name, reviewer_email, reviewer_mobile, ip_address, device_info)
    
    # run_query returns True on success if commit=True
    return run_query(query, params, commit=True)