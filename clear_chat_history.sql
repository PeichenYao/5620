-- Clear chat message history from ecommerce.db
-- This script will delete all chat messages and conversations

-- Begin transaction
BEGIN TRANSACTION;

-- Disable foreign key constraints temporarily
PRAGMA foreign_keys = OFF;

-- Delete all chat messages first (due to foreign key constraints)
DELETE FROM chat_messages;

-- Delete all chat conversations
DELETE FROM chat_conversations;

-- Re-enable foreign key constraints
PRAGMA foreign_keys = ON;

-- Commit the transaction
COMMIT;

-- Show the results
SELECT 'Chat messages cleared. Count: ' || COUNT(*) FROM chat_messages;
SELECT 'Chat conversations cleared. Count: ' || COUNT(*) FROM chat_conversations;

-- Vacuum the database to reclaim space
VACUUM;