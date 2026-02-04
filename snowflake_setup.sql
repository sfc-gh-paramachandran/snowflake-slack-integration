-- ============================================================
-- Snowflake Slack Integration Setup
-- ============================================================
-- This script sets up the objects needed to send messages 
-- from Snowflake to Slack via webhook notifications.
-- ============================================================

-- Step 1: Create a schema (modify database/schema names as needed)
-- ============================================================
CREATE SCHEMA IF NOT EXISTS TEMP.MY_SLACK_INTEGRATION;


-- Step 2: Create a secret to store the webhook URL
-- ============================================================
-- Get your webhook URL from Slack:
--   https://api.slack.com/apps → Your App → Incoming Webhooks
-- 
-- The webhook URL looks like:
--   https://hooks.slack.com/services/TXXXXX/BXXXXX/xxxxxxxxxxxxxx
--
-- Extract the part after /services/ for the SECRET_STRING:
--   TXXXXX/BXXXXX/xxxxxxxxxxxxxx

CREATE OR REPLACE SECRET TEMP.MY_SLACK_INTEGRATION.SLACK_WEBHOOK_SECRET
  TYPE = GENERIC_STRING
  SECRET_STRING = '<YOUR_WEBHOOK_SECRET_HERE>'  -- e.g., 'T02BSG1HZ/B0ACZCXARAM/xxx...'
  COMMENT = 'Slack webhook secret for notifications';


-- Step 3: Create the notification integration
-- ============================================================
-- Note: SNOWFLAKE_WEBHOOK_SECRET is a placeholder that gets replaced
-- with the actual secret value at runtime.

CREATE OR REPLACE NOTIFICATION INTEGRATION MY_SLACK_WEBHOOK_INT
  TYPE = WEBHOOK
  ENABLED = TRUE
  WEBHOOK_URL = 'https://hooks.slack.com/services/SNOWFLAKE_WEBHOOK_SECRET'
  WEBHOOK_SECRET = TEMP.MY_SLACK_INTEGRATION.SLACK_WEBHOOK_SECRET
  WEBHOOK_BODY_TEMPLATE = '{"text": "SNOWFLAKE_WEBHOOK_MESSAGE"}'
  WEBHOOK_HEADERS = ('Content-Type' = 'application/json')
  COMMENT = 'Slack webhook integration for sending notifications';


-- Step 4: Test sending a message
-- ============================================================
CALL SYSTEM$SEND_SNOWFLAKE_NOTIFICATION(
  SNOWFLAKE.NOTIFICATION.TEXT_PLAIN(
    SNOWFLAKE.NOTIFICATION.SANITIZE_WEBHOOK_CONTENT('Hello from Snowflake!')
  ),
  SNOWFLAKE.NOTIFICATION.INTEGRATION('MY_SLACK_WEBHOOK_INT')
);


-- ============================================================
-- Usage Examples
-- ============================================================

-- Simple text message
CALL SYSTEM$SEND_SNOWFLAKE_NOTIFICATION(
  SNOWFLAKE.NOTIFICATION.TEXT_PLAIN(
    SNOWFLAKE.NOTIFICATION.SANITIZE_WEBHOOK_CONTENT('Your pipeline completed successfully!')
  ),
  SNOWFLAKE.NOTIFICATION.INTEGRATION('MY_SLACK_WEBHOOK_INT')
);

-- Message with dynamic content (in a stored procedure)
/*
CREATE OR REPLACE PROCEDURE send_alert(message VARCHAR)
RETURNS VARCHAR
LANGUAGE SQL
AS
BEGIN
  CALL SYSTEM$SEND_SNOWFLAKE_NOTIFICATION(
    SNOWFLAKE.NOTIFICATION.TEXT_PLAIN(
      SNOWFLAKE.NOTIFICATION.SANITIZE_WEBHOOK_CONTENT(:message)
    ),
    SNOWFLAKE.NOTIFICATION.INTEGRATION('MY_SLACK_WEBHOOK_INT')
  );
  RETURN 'Message sent';
END;

-- Usage:
CALL send_alert('Alert: High CPU usage detected!');
*/


-- ============================================================
-- Cleanup (if needed)
-- ============================================================
-- DROP NOTIFICATION INTEGRATION MY_SLACK_WEBHOOK_INT;
-- DROP SECRET TEMP.MY_SLACK_INTEGRATION.SLACK_WEBHOOK_SECRET;
-- DROP SCHEMA TEMP.MY_SLACK_INTEGRATION;
