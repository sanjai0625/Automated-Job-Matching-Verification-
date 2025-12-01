-- ARCHIVED SQL: The project moved to SQLAlchemy and migrations.
-- The original schema has been copied to web_app/legacy/database_schema.sql
-- Use Flask-Migrate (alembic) for upgrades in the new codebase.

-- ============================================
-- 1. USERS TABLE (Aligned with MySQL naming and structure from Python modules)
-- ============================================
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY, -- Renamed to 'id' for consistency with Python logic
    email VARCHAR(255) NOT NULL UNIQUE,
    -- Removed email_type, full_name, hashed_password, mobile, mobile_verified 
    -- as they were not referenced by review_module.py's table definition
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 2. COMPANIES TABLE (Aligned with MySQL naming and structure from Python modules)
-- ============================================
CREATE TABLE companies (
    id INT AUTO_INCREMENT PRIMARY KEY, -- Renamed to 'id' for consistency with Python logic
    name VARCHAR(100) NOT NULL UNIQUE, -- Renamed to 'name' for consistency
    description TEXT
);

-- ============================================
-- 3. REVIEWS TABLE (CRITICAL FIX: Consolidated Analysis Data)
-- This table now includes all sentiment and fake detection metrics, 
-- making it compatible with the 'reviews' table defined in review_module.py.
-- ============================================
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY, -- Renamed to 'id' for consistency with Python logic
    user_id INT NOT NULL,
    company_id INT NOT NULL,
    review_text TEXT NOT NULL,
    rating TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5), -- TINYINT matches the required range
    
    -- Analysis fields added here for DENORMALIZATION (CRITICAL FIX):
    sentiment_label VARCHAR(50), -- Stores 'POSITIVE', 'NEGATIVE', 'NEUTRAL'
    sentiment_score DECIMAL(5,4), -- Stores score like 0.8500 (Matches review_module.py)
    fake_score DECIMAL(5,4), -- Stores score like 0.2500 (Matches review_module.py)
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (company_id) REFERENCES companies(id)
);

-- ============================================
-- 4. OTP LOGS TABLE (CRITICAL FIX: Aligned with corrected review_module.py)
-- This schema is mandatory for the login_system.py to function.
-- ============================================
CREATE TABLE otp_logs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    otp_code VARCHAR(6) NOT NULL,
    timestamp INT NOT NULL, -- Stores Unix timestamp from Python's time.time()
    is_verified BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Removed the following tables for compatibility:
-- job_posts (Not needed for the core review app)
-- review_sentiment, duplicate_checks, fake_detections (Consolidated into reviews table)
-- verification_log (Redundant, as otp_logs serves the verification purpose)

-- ============================================
-- 5. INSERT SAMPLE COMPANY DATA (Aligned with new schema)
-- ============================================
INSERT INTO companies (name, description) VALUES
('TechCorp Solutions', 'A leading provider of cutting-edge software and hardware.'),
('Global Finance Group', 'Specializes in investment banking and asset management.'),
('Retail Innovate Inc.', 'A fast-growing e-commerce platform.'),
('Clean Energy Start', 'Focuses on sustainable and renewable energy sources.'),
('Skyline Media', 'Digital advertising and content creation agency.'),
('Quantum Analytics', 'Big data and machine learning specialists.'),
('BlueWave Technologies', 'Specializes in mobile development and cloud services.');


-- ============================================
-- 6. INSERT SAMPLE USER DATA (Aligned with new schema)
-- ============================================
INSERT INTO users (email)
VALUES
('test.user1@college.edu'),
('test.user2@company.com'),
('test.user3@college.edu');


-- ============================================
-- 7. INSERT SAMPLE REVIEWS (Including analytical fields)
-- ============================================

-- Assuming: 
-- Company IDs: 1 (TechCorp), 2 (Global Finance)
-- User IDs: 1 (test.user1), 2 (test.user2)

INSERT INTO reviews (company_id, user_id, review_text, rating, sentiment_label, sentiment_score, fake_score) VALUES
(
    1, 1, 
    'The team at TechCorp is great, truly an excellent place to start your career. Compensation is above average.', 
    5, 
    'POSITIVE', 
    0.8500, 
    0.1500
),
(
    2, 2, 
    'Management is slow to react, and communication is poor. Overall a disappointing experience.', 
    2, 
    'NEGATIVE', 
    0.9000, 
    0.2200
),
(
    1, 3, 
    'Average company, nothing special to mention. The cafeteria food is okay.', 
    3, 
    'NEUTRAL', 
    0.6000, 
    0.1800
);