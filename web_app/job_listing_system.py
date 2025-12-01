"""
ARCHIVED: legacy job listing system

The project now uses SQLAlchemy models (web_app/models.py) and ORM-based
operations. The original MySQL-based functions were moved to
`web_app/legacy/job_listing_system.py` for reference.
"""

raise RuntimeError('This module is archived. See web_app/legacy/job_listing_system.py')

# --- Setup Table Function (Corrected Name) ---
def setup_job_listing_tables(db): # Corrected name to match app.py
    """
    Creates the 'job_listings' table in the database.
    NOTE: The table name used internally is job_listings.
    """
    cursor = None
    try:
        cursor = db.cursor()
        job_listings_table = """
        CREATE TABLE IF NOT EXISTS job_listings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            poster_id INT NOT NULL, 
            title VARCHAR(255) NOT NULL,
            company VARCHAR(255) NOT NULL,
            location VARCHAR(255) NOT NULL,
            description TEXT NOT NULL,
            salary DECIMAL(10, 2), 
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (poster_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
        cursor.execute(job_listings_table)
        db.commit()
        logger.info("Table 'job_listings' ensured to exist.")
    except mysql.connector.Error as e:
        logger.error(f"Error setting up job_listings table: {e}")
    finally:
        if cursor:
            cursor.close()

# --- Job Listing Fetching (CRITICAL FIX: Renamed/Replaced 'get_all_job_listings') ---

def get_recent_job_listings(db, limit=10): 
    """
    Fetches the most recent job listings from the database.
    (This function name MUST be used to match app.py)
    """
    cursor = None
    listings = []
    try:
        cursor = db.cursor(dictionary=True)
        # Query uses LIMIT to only fetch the most recent listings
        sql = """
        SELECT id, title, company, description, location, created_at, salary
        FROM job_listings 
        ORDER BY created_at DESC 
        LIMIT %s
        """
        cursor.execute(sql, (limit,))
        listings = cursor.fetchall()
        
        # MySQL Connector handles datetime objects correctly, so the complex string parsing
        # logic is no longer needed. We are keeping the code simple and clean.
        
        return listings
    except Exception as e:
        logger.error(f"Error fetching recent job listings: {e}")
        return []
    finally:
        if cursor:
            cursor.close()

def get_job_listing_by_id(db, job_id):
    """Retrieves a single job listing by ID."""
    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM job_listings WHERE id = %s", (job_id,))
        listing = cursor.fetchone()
        
        # Simple fetch, no complex parsing needed
        return listing
    except Exception as e:
        logger.error(f"Error retrieving job {job_id}: {e}")
        return None
    finally:
        if cursor:
            cursor.close()

def add_job_listing(db, user_id, title, company, location, description, salary=None):
    """Adds a new job listing to the database."""
    cursor = None
    try:
        cursor = db.cursor()
        query = """
        INSERT INTO job_listings (poster_id, title, company, location, description, salary)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        # Note: 'user_id' parameter maps to 'poster_id' column
        cursor.execute(query, (user_id, title, company, location, description, salary))
        db.commit()
        return True
    except Exception as e:
        logger.error(f"Error adding job listing for user {user_id}: {e}")
        if db.is_connected():
            db.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
            
def delete_job_listing(db, job_id, user_id):
    """Deletes a job listing, only if the user is the poster."""
    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            "DELETE FROM job_listings WHERE id = %s AND poster_id = %s",
            (job_id, user_id)
        )
        db.commit()
        rows_affected = cursor.rowcount
        
        if rows_affected > 0:
            logger.info(f"Job {job_id} deleted by owner {user_id}")
            return True
        else:
            logger.warning(f"Attempted deletion of job {job_id} failed. User {user_id} may not be owner or job does not exist.")
            return False
    except Exception as e:
        logger.error(f"Error deleting job listing: {e}")
        return False
    finally:
        if cursor:
            cursor.close()