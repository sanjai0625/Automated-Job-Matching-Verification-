"""
ARCHIVED: legacy login system

The project now uses Flask-Login with hashed passwords. The original
MySQL/OTP-based login implementation has been copied to
`web_app/legacy/login_system.py` for reference. This file is left as
an archive pointer to avoid accidental use.
"""

raise RuntimeError('This module is archived. See web_app/legacy/login_system.py')

# --- Database Setup (Initialization) ---

def setup_login_tables(db):
    """
    Creates the 'users' and 'otp_logs' tables.
    CRITICAL: Drops all dependent tables (otp_logs and job_listings)
    BEFORE dropping the referenced table (users).
    This function is only called by 'flask init-db'.
    """
    cursor = db.cursor()

    # 1. DROP DEPENDENT TABLES FIRST (due to foreign key constraints)
    try:
        # Drop table that references 'users' (OTP logs)
        cursor.execute("DROP TABLE IF EXISTS otp_logs")
        logger.info("Table 'otp_logs' dropped.")
        # Drop table that references 'users' (job_listings)
        cursor.execute("DROP TABLE IF EXISTS job_listings")
        logger.info("Table 'job_listings' dropped.")
        # Drop table that references 'users' (verification_log - user's legacy fix)
        cursor.execute("DROP TABLE IF EXISTS verification_log")
        logger.info("Table 'verification_log' dropped.")
    except mysql.connector.Error as err:
        logger.error(f"MySQL dependent table drop error: {err}")

    # 2. DROP REFERENCED TABLE LAST (users)
    try:
        cursor.execute("DROP TABLE IF EXISTS users")
        logger.info("Table 'users' dropped.")
    except mysql.connector.Error as err:
        logger.error(f"MySQL users table drop error: {err}")

    # 3. CREATE USERS TABLE (Email-based, no password)
    users_table_query = """
    CREATE TABLE users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(255) UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    try:
        cursor.execute(users_table_query)
        logger.info("Table 'users' created.")
    except mysql.connector.Error as err:
        logger.error(f"MySQL users table creation error: {err}")

    # 4. CREATE OTP LOGS TABLE (References users.id)
    otp_logs_table_query = """
    CREATE TABLE otp_logs (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        otp_code VARCHAR(6) NOT NULL,
        expiration_time DATETIME NOT NULL,
        is_used BOOLEAN DEFAULT FALSE,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    """
    try:
        cursor.execute(otp_logs_table_query)
        logger.info("Table 'otp_logs' created.")
    except mysql.connector.Error as err:
        logger.error(f"MySQL OTP log table creation error: {err}")
        
    db.commit()


# --- Utility Functions (OTP Logic) ---

def get_user_email_by_id(db, user_id):
    """Retrieves a user's email given their user_id."""
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT email FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    return user['email'] if user else None


def get_or_create_user_id(db, email):
    """Gets the user ID by email, or creates a new user if none exists."""
    cursor = db.cursor()
    
    # Check if user exists
    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    result = cursor.fetchone()

    if result:
        return result[0]
    else:
        # Create new user
        cursor.execute("INSERT INTO users (email) VALUES (%s)", (email,))
        db.commit()
        return cursor.lastrowid


def generate_otp():
    """Generates a random 6-digit OTP."""
    return str(random.randint(100000, 999999))


def send_email(email, otp_code):
    """Sends the OTP code via email."""
    # NOTE: You MUST configure config.py with your SMTP settings (SMTP_SERVER, SMTP_PORT, etc.)
    msg = MIMEText(f"Your Job Portal verification code is: {otp_code}. It is valid for {config.OTP_EXPIRY_MINUTES} minutes.")
    msg['Subject'] = 'Job Portal Login Verification Code'
    msg['From'] = config.SMTP_USER
    msg['To'] = email

    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_USER, email, msg.as_string())
        logger.info(f"Successfully sent OTP to {email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {email}: {e}")
        return False


def send_otp_and_save_log(db, email):
    """Generates OTP, saves it to the database, and attempts to send email."""
    try:
        user_id = get_or_create_user_id(db, email)
        otp_code = generate_otp()
        expiry_time = datetime.now() + timedelta(minutes=config.OTP_EXPIRY_MINUTES)
        
        # Save log to DB
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO otp_logs (user_id, otp_code, expiration_time) VALUES (%s, %s, %s)",
            (user_id, otp_code, expiry_time)
        )
        db.commit()

        # Send email
        if send_email(email, otp_code):
            return True, user_id
        else:
            return False, user_id
            
    except Exception as e:
        logger.error(f"Error in send_otp_and_save_log: {e}")
        return False, None


def verify_otp_and_get_user_id(db, user_id, otp_code):
    """Verifies the OTP code for the given user ID."""
    cursor = db.cursor()
    
    # Find the most recent, unused, unexpired OTP for this user
    cursor.execute("""
        SELECT id, expiration_time 
        FROM otp_logs 
        WHERE user_id = %s 
        AND otp_code = %s 
        AND is_used = FALSE 
        ORDER BY expiration_time DESC 
        LIMIT 1
    """, (user_id, otp_code))
    
    result = cursor.fetchone()
    
    if result:
        log_id, expiration_time = result
        
        if datetime.now() < expiration_time:
            # OTP is valid! Mark as used.
            cursor.execute("UPDATE otp_logs SET is_used = TRUE WHERE id = %s", (log_id,))
            db.commit()
            return user_id
        else:
            # OTP expired
            logger.warning(f"OTP expired for user_id {user_id}")
            return None
    else:
        # OTP not found or already used
        logger.warning(f"Invalid OTP code {otp_code} for user_id {user_id}")
        return None