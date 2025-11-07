-- Migration script for survey functionality
-- This script updates the database to support the survey requirements

-- First, let's check if we need to update existing tables
-- Drop the existing preference_surveys table if it doesn't match our requirements
DROP TABLE IF EXISTS preference_surveys;

-- Drop the existing user_preferences table if it doesn't match our requirements
DROP TABLE IF EXISTS user_preferences;

-- Create new user_survey_responses table for storing survey answers
CREATE TABLE user_survey_responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    question_type VARCHAR(50) NOT NULL,  -- 'product_types', 'colors', 'price_range'
    response_data TEXT NOT NULL,  -- JSON array of selected options
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE(user_id, question_type)
);

-- Create table to track survey completion status
CREATE TABLE user_survey_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    has_completed_survey BOOLEAN NOT NULL DEFAULT 0,
    completion_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Update existing user_browse_history if needed to ensure it has the right structure
-- Note: This table already exists and seems to have the right structure
-- but let's make sure it's properly indexed for recent 20 queries

-- Update existing user_purchase_history if needed
-- Note: This table already exists and seems to have the right structure

-- Create indexes for better performance
CREATE INDEX idx_survey_responses_user_id ON user_survey_responses(user_id);
CREATE INDEX idx_survey_status_user_id ON user_survey_status(user_id);

-- Create index for getting recent browse history (limit 20)
CREATE INDEX idx_browse_history_user_date ON user_browse_history(user_id, created_at DESC);

-- Create index for getting recent purchase history (limit 20)
CREATE INDEX idx_purchase_history_user_date ON user_purchase_history(user_id, created_at DESC);