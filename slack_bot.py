"""
Slack Bot using Socket Mode

Listens for messages in Slack channels and prints them to your terminal.
Can also respond to @mentions and keywords.

Run with:
    pip install slack-bolt
    export SLACK_BOT_TOKEN=xoxb-your-bot-token
    export SLACK_APP_TOKEN=xapp-your-app-token
    python slack_bot.py
"""

import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

# Initialize app with bot token
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))


@app.event("message")
def handle_message(event, say, logger):
    """Handle all messages in channels the bot is in"""
    # Ignore bot messages to prevent loops
    if event.get("subtype") == "bot_message":
        return
    
    user = event.get("user", "unknown")
    text = event.get("text", "")
    channel = event.get("channel", "")
    
    # Print to terminal
    print(f"\n{'='*50}")
    print(f"Channel: {channel}")
    print(f"User: {user}")
    print(f"Message: {text}")
    print(f"{'='*50}\n")
    
    # Respond to specific keywords
    if "hello bot" in text.lower():
        say(f"Hey <@{user}>! I heard you!")


@app.event("app_mention")
def handle_mention(event, say, logger):
    """Respond when someone @mentions the bot"""
    user = event.get("user", "unknown")
    text = event.get("text", "")
    
    print(f"\n*** BOT MENTIONED ***")
    print(f"User: {user}")
    print(f"Message: {text}")
    print(f"*********************\n")
    
    say(f"Hi <@{user}>! You mentioned me. How can I help?")


if __name__ == "__main__":
    print("Starting Slack bot in Socket Mode...")
    print("Listening for messages... (Ctrl+C to stop)\n")
    
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    handler.start()
