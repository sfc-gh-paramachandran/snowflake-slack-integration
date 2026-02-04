# Snowflake Slack Integration

Send and receive Slack messages using Snowflake's native webhook notifications and a Python bot.

## Features

- **Send messages to Slack** from Snowflake using native Notification Integrations
- **Receive messages from Slack** on your local machine using a Python bot with Socket Mode

## Architecture

```
┌─────────────┐     Webhook      ┌─────────────┐
│  Snowflake  │ ───────────────► │    Slack    │
└─────────────┘                  └─────────────┘
                                       │
                                       │ Socket Mode
                                       ▼
                                ┌─────────────┐
                                │  Your Bot   │
                                │  (Python)   │
                                └─────────────┘
```

---

## Part 1: Send Messages from Snowflake to Slack

### Step 1: Create a Slack App with Incoming Webhook

1. Go to https://api.slack.com/apps
2. Click **Create New App** → **From scratch**
3. Name your app (e.g., "Snowflake Alerts") and select your workspace
4. Go to **Incoming Webhooks** (left sidebar)
5. Toggle **Activate Incoming Webhooks** to ON
6. Click **Add New Webhook to Workspace**
7. Select the channel to post to → Click **Allow**
8. Copy the **Webhook URL** (looks like `https://hooks.slack.com/services/T.../B.../xxx...`)

### Step 2: Create Snowflake Objects

Run these SQL commands in Snowflake (replace placeholders with your values):

```sql
-- 1. Create a schema to hold your objects
CREATE SCHEMA IF NOT EXISTS YOUR_DB.YOUR_SCHEMA;

-- 2. Create a secret to store the webhook URL securely
-- Extract the part after /services/ from your webhook URL
CREATE OR REPLACE SECRET YOUR_DB.YOUR_SCHEMA.SLACK_WEBHOOK_SECRET
  TYPE = GENERIC_STRING
  SECRET_STRING = 'T.../B.../xxx...'  -- Your webhook secret
  COMMENT = 'Slack webhook secret';

-- 3. Create the notification integration
CREATE OR REPLACE NOTIFICATION INTEGRATION YOUR_SLACK_WEBHOOK_INT
  TYPE = WEBHOOK
  ENABLED = TRUE
  WEBHOOK_URL = 'https://hooks.slack.com/services/SNOWFLAKE_WEBHOOK_SECRET'
  WEBHOOK_SECRET = YOUR_DB.YOUR_SCHEMA.SLACK_WEBHOOK_SECRET
  WEBHOOK_BODY_TEMPLATE = '{"text": "SNOWFLAKE_WEBHOOK_MESSAGE"}'
  WEBHOOK_HEADERS = ('Content-Type' = 'application/json')
  COMMENT = 'Slack webhook integration';
```

### Step 3: Send a Message

```sql
CALL SYSTEM$SEND_SNOWFLAKE_NOTIFICATION(
  SNOWFLAKE.NOTIFICATION.TEXT_PLAIN(
    SNOWFLAKE.NOTIFICATION.SANITIZE_WEBHOOK_CONTENT('Hello from Snowflake!')
  ),
  SNOWFLAKE.NOTIFICATION.INTEGRATION('YOUR_SLACK_WEBHOOK_INT')
);
```

---

## Part 2: Receive Messages from Slack (Python Bot)

### Step 1: Configure Your Slack App for Socket Mode

Using the same app from Part 1:

1. Go to https://api.slack.com/apps → Select your app
2. **Socket Mode** (left sidebar):
   - Toggle **Enable Socket Mode** to ON
   - Click **Generate** to create an App-Level Token
   - Name it (e.g., `socket-token`)
   - Add scope: `connections:write`
   - Click **Generate** and copy the token (`xapp-...`)

3. **OAuth & Permissions** (left sidebar):
   - Under **Bot Token Scopes**, add:
     - `channels:history`
     - `channels:read`
     - `chat:write`
     - `app_mentions:read`
   - Copy your **Bot Token** (`xoxb-...`)

4. **Event Subscriptions** (left sidebar):
   - Toggle **Enable Events** to ON
   - Under **Subscribe to bot events**, add:
     - `message.channels`
     - `app_mention`
   - Click **Save Changes**

5. **Install App** (left sidebar):
   - Click **Reinstall to Workspace** → **Allow**

### Step 2: Set Up the Python Bot

```bash
# Install dependencies
pip install slack-bolt

# Set environment variables
export SLACK_BOT_TOKEN=xoxb-your-bot-token
export SLACK_APP_TOKEN=xapp-your-app-token

# Run the bot
python slack_bot.py
```

### Step 3: Invite the Bot to Your Channel

In Slack, go to your channel and type:
```
/invite @YourAppName
```

Or: Click channel name → **Integrations** → **Add an App** → Find your app

### Step 4: Test It

- Send a message in the channel → It prints in your terminal
- Type `hello bot` → Bot replies
- @mention the bot → Bot responds

---

## Files

| File | Description |
|------|-------------|
| `slack_bot.py` | Python bot that listens for Slack messages |
| `snowflake_setup.sql` | SQL commands to set up Snowflake integration |
| `.env.example` | Example environment variables |

---

## Troubleshooting

### Messages not appearing in terminal
- Make sure the bot is invited to the channel (`/invite @AppName`)
- Check Event Subscriptions are enabled with `message.channels`
- Reinstall the app after changing scopes

### Webhook not posting to Slack
- Verify the webhook URL is correct
- Check the secret matches the part after `/services/`
- Test the webhook with curl:
  ```bash
  curl -X POST -H 'Content-type: application/json' \
    --data '{"text":"Test"}' \
    YOUR_WEBHOOK_URL
  ```

### App name has spaces (can't invite)
- Click channel name → Integrations → Add an App (instead of /invite)

---

## Resources

- [Snowflake Webhook Notifications Docs](https://docs.snowflake.com/en/user-guide/notifications/webhook-notifications)
- [Slack Bolt for Python](https://slack.dev/bolt-python/concepts)
- [Slack API](https://api.slack.com/)

---

## Credits

Created with [Cortex Code](https://docs.snowflake.com/user-guide/snowflake-cortex/cortex-agents)
