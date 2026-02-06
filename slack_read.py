"""
Slack Channel Reader - Fetch messages by timestamp range

Usage as module:
    from slack_read import get_messages
    messages = get_messages(oldest=1707100800, latest=1707187200)
    messages = get_messages(oldest="2025-02-05", latest="2025-02-06")

Usage from CLI:
    python slack_read.py --from 2025-02-05 --to 2025-02-06
    python slack_read.py --from 2025-02-05T10:00:00 --to 2025-02-05T18:00:00
"""

import os
from datetime import datetime
from slack_sdk import WebClient

SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
DEFAULT_CHANNEL_ID = "C0ACE4C10E7"  # test-da-alerts


def parse_timestamp(ts):
    """Convert various timestamp formats to Unix timestamp"""
    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        return float(ts)
    if isinstance(ts, str):
        # Try ISO format first
        for fmt in ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"]:
            try:
                return datetime.strptime(ts, fmt).timestamp()
            except ValueError:
                continue
    raise ValueError(f"Cannot parse timestamp: {ts}")


def get_messages(oldest=None, latest=None, channel_id=None, limit=100, fetch_all=False):
    """
    Fetch messages from a Slack channel between two timestamps.
    
    Args:
        oldest: Start timestamp (Unix timestamp, or string like "2025-02-05")
        latest: End timestamp (Unix timestamp, or string like "2025-02-06")
        channel_id: Slack channel ID (defaults to test-da-alerts)
        limit: Max messages per request (default 100)
        fetch_all: If True, paginate to get ALL messages (ignores limit)
    
    Returns:
        List of dicts with keys: ts, user, text, datetime
    """
    client = WebClient(token=SLACK_BOT_TOKEN)
    channel_id = channel_id or DEFAULT_CHANNEL_ID
    
    kwargs = {"channel": channel_id, "limit": 200 if fetch_all else limit}
    
    if oldest is not None:
        kwargs["oldest"] = str(parse_timestamp(oldest))
    if latest is not None:
        kwargs["latest"] = str(parse_timestamp(latest))
    
    all_raw_messages = []
    
    while True:
        response = client.conversations_history(**kwargs)
        raw_messages = response.get("messages", [])
        all_raw_messages.extend(raw_messages)
        
        # Check for more pages
        if fetch_all and response.get("has_more"):
            kwargs["cursor"] = response["response_metadata"]["next_cursor"]
            print(f"  Fetched {len(all_raw_messages)} messages...", flush=True)
        else:
            break
    
    # Parse and return in chronological order (oldest first)
    messages = []
    for msg in reversed(all_raw_messages):
        ts = float(msg.get("ts", 0))
        messages.append({
            "ts": ts,
            "user": msg.get("user", "bot"),
            "text": msg.get("text", ""),
            "datetime": datetime.fromtimestamp(ts).isoformat()
        })
    
    return messages


def watch(channel_id=None, interval=5):
    """
    Watch for new messages in a loop.
    
    Args:
        channel_id: Slack channel ID
        interval: Seconds between polls (default 5)
    """
    import time
    
    channel_id = channel_id or DEFAULT_CHANNEL_ID
    last_ts = None
    
    print(f"Watching for new messages (polling every {interval}s)... Ctrl+C to stop\n")
    
    while True:
        try:
            messages = get_messages(oldest=last_ts, channel_id=channel_id, limit=20)
            
            for msg in messages:
                # Skip if we've already seen this message
                if last_ts and msg['ts'] <= float(last_ts):
                    continue
                print(f"[{msg['datetime']}] {msg['user']}: {msg['text']}")
                last_ts = msg['ts']
            
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopped watching.")
            break


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Read Slack messages by timestamp range")
    parser.add_argument("--from", "-f", dest="oldest", help="Start timestamp (YYYY-MM-DD or Unix)")
    parser.add_argument("--to", "-t", dest="latest", help="End timestamp (YYYY-MM-DD or Unix)")
    parser.add_argument("--channel", "-c", default=DEFAULT_CHANNEL_ID, help="Channel ID")
    parser.add_argument("--limit", "-n", type=int, default=100, help="Max messages")
    parser.add_argument("--all", "-a", action="store_true", dest="fetch_all", help="Fetch ALL messages (paginated)")
    parser.add_argument("--watch", "-w", action="store_true", help="Watch for new messages in a loop")
    parser.add_argument("--interval", "-i", type=int, default=5, help="Poll interval in seconds (with --watch)")
    
    args = parser.parse_args()
    
    if args.watch:
        watch(channel_id=args.channel, interval=args.interval)
    else:
        messages = get_messages(
            oldest=args.oldest,
            latest=args.latest,
            channel_id=args.channel,
            limit=args.limit,
            fetch_all=args.fetch_all
        )
        
        for msg in messages:
            print(f"[{msg['datetime']}] {msg['user']}: {msg['text']}")
