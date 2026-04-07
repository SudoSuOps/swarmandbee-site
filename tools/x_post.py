#!/usr/bin/env python3
"""Post a tweet or thread to X (Twitter) via OAuth 1.0a with image support.

Usage:
    # Single tweet
    python3 x_post.py "your tweet text here"

    # With image
    python3 x_post.py --image /path/to/image.png "your tweet text"

    # Thread (pipe JSON array)
    echo '[{"text":"tweet 1","image":"/path/img.png"},{"text":"tweet 2"}]' | python3 x_post.py --thread

    # Thread simple (no images)
    echo '["tweet 1", "tweet 2"]' | python3 x_post.py --thread

    # Dry run (preview only)
    python3 x_post.py --dry "your tweet text"
"""
import json
import sys
from pathlib import Path

CREDS_PATH = Path.home() / ".config" / "swarm" / "x_credentials.json"


def load_creds():
    if not CREDS_PATH.exists():
        print(f"ERROR: Credentials not found at {CREDS_PATH}", file=sys.stderr)
        print("Run the OAuth setup first.", file=sys.stderr)
        sys.exit(1)
    creds = json.loads(CREDS_PATH.read_text())
    if not creds.get("access_token"):
        print("ERROR: access_token is empty. Run OAuth PIN flow.", file=sys.stderr)
        sys.exit(1)
    return creds


def get_client(creds):
    import tweepy
    return tweepy.Client(
        consumer_key=creds["api_key"],
        consumer_secret=creds["api_secret"],
        access_token=creds["access_token"],
        access_token_secret=creds["access_token_secret"],
    )


def get_api_v1(creds):
    """Get v1.1 API for media uploads (v2 doesn't support media upload directly)."""
    import tweepy
    auth = tweepy.OAuth1UserHandler(
        creds["api_key"], creds["api_secret"],
        creds["access_token"], creds["access_token_secret"],
    )
    return tweepy.API(auth)


def upload_media(api_v1, image_path):
    """Upload an image and return the media_id."""
    p = Path(image_path)
    if not p.exists():
        print(f"ERROR: Image not found: {p}", file=sys.stderr)
        return None
    media = api_v1.media_upload(str(p))
    return media.media_id


def post_tweet(client, text, media_ids=None):
    """Post a single tweet. Returns tweet ID and URL."""
    kwargs = {"text": text}
    if media_ids:
        kwargs["media_ids"] = media_ids
    resp = client.create_tweet(**kwargs)
    tweet_id = resp.data["id"]
    url = f"https://x.com/swarmandbee/status/{tweet_id}"
    return tweet_id, url


def post_thread(client, tweets, api_v1=None):
    """Post a thread. tweets is list of dicts: {text, image?} or list of strings.
    Returns list of (id, url)."""
    results = []
    reply_to = None
    for item in tweets:
        if isinstance(item, str):
            text, image = item, None
        else:
            text, image = item.get("text", ""), item.get("image")

        kwargs = {"text": text}
        if reply_to:
            kwargs["in_reply_to_tweet_id"] = reply_to

        # Upload image if provided
        if image and api_v1:
            mid = upload_media(api_v1, image)
            if mid:
                kwargs["media_ids"] = [mid]

        resp = client.create_tweet(**kwargs)
        tweet_id = resp.data["id"]
        url = f"https://x.com/swarmandbee/status/{tweet_id}"
        results.append((tweet_id, url))
        reply_to = tweet_id
    return results


def main():
    args = sys.argv[1:]
    dry_run = "--dry" in args
    is_thread = "--thread" in args
    image_path = None

    # Extract --image flag
    clean_args = []
    i = 0
    while i < len(args):
        if args[i] == "--image" and i + 1 < len(args):
            image_path = args[i + 1]
            i += 2
        elif args[i] in ("--dry", "--thread"):
            i += 1
        else:
            clean_args.append(args[i])
            i += 1

    if is_thread:
        raw = sys.stdin.read()
        parsed = json.loads(raw)
        # Normalize: list of strings → list of dicts
        tweets = []
        for item in parsed:
            if isinstance(item, str):
                tweets.append({"text": item})
            else:
                tweets.append(item)
    elif clean_args:
        tweets = [{"text": " ".join(clean_args), "image": image_path}]
    else:
        print("Usage: x_post.py [--dry] [--thread] [--image path] \"tweet text\"", file=sys.stderr)
        sys.exit(1)

    # Validate lengths
    for i, t in enumerate(tweets):
        text = t["text"] if isinstance(t, dict) else t
        if len(text) > 280:
            print(f"ERROR: Tweet {i+1} is {len(text)} chars (max 280)", file=sys.stderr)
            sys.exit(1)

    if dry_run:
        print("═══ DRY RUN ═══")
        for i, t in enumerate(tweets):
            text = t["text"] if isinstance(t, dict) else t
            img = t.get("image", "") if isinstance(t, dict) else ""
            print(f"\n[{i+1}/{len(tweets)}] ({len(text)} chars){' + IMAGE: ' + img if img else ''}")
            print(text)
        print("\n(not posted)")
        return

    creds = load_creds()
    client = get_client(creds)
    api_v1 = get_api_v1(creds)

    if len(tweets) == 1:
        media_ids = None
        img = tweets[0].get("image")
        if img:
            mid = upload_media(api_v1, img)
            if mid:
                media_ids = [mid]
        tweet_id, url = post_tweet(client, tweets[0]["text"], media_ids)
        print(json.dumps({"tweet_id": tweet_id, "url": url}))
    else:
        results = post_thread(client, tweets, api_v1)
        print(json.dumps([{"tweet_id": tid, "url": url} for tid, url in results]))


if __name__ == "__main__":
    main()
