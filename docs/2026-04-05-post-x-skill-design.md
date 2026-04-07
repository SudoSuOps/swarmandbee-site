# /post-x Skill Design Spec

**Date**: 2026-04-05
**Status**: Approved

## Purpose

Slash command that reads a blog post, generates an X thread in founder voice (Karpathy-style build-in-public), previews it, and posts on approval via X API v2.

## Flow

```
/post-x [url or "latest"]
  → Read blog HTML, extract post content
  → Generate 1-3 tweet thread (founder voice, real numbers, CRE metaphors)
  → Preview in terminal
  → User approves → Post via X API v2 (OAuth 1.0a)
  → Return link to live tweet
```

## Voice Rules (baked into generation prompt)

- First person, build-in-public
- Lead with what shipped, not plans
- Real numbers always (0.849, 19K deeds, 10 data points)
- CRE metaphors when natural (inspection report, curb appeal, location)
- No hashtags, no emojis, no "excited to announce"
- Karpathy cadence: short sentences, one idea per line
- End with link, not pitch
- Max 280 chars per tweet, thread if content warrants it

## Components

### 1. Skill file
`~/.claude/commands/post-x.md` — slash command that:
- Accepts URL argument or defaults to latest blog post
- Fetches blog HTML, strips tags, extracts latest post content
- Generates thread via Claude (inline, no external LLM call)
- Shows preview, waits for approval
- Calls Python poster script on approval

### 2. X API poster
`~/swarmandbee-site/tools/x_post.py` — Python script:
- Uses `tweepy` with OAuth 1.0a
- Accepts thread as JSON stdin or arguments
- Posts tweet or thread (reply chain)
- Returns tweet URL
- Credentials from `~/.config/swarm/x_credentials.json`

### 3. Credentials file
`~/.config/swarm/x_credentials.json`:
```json
{
  "api_key": "...",
  "api_secret": "...",
  "access_token": "...",
  "access_token_secret": "..."
}
```
Not committed to any repo. Created once during setup.

## Dependencies

- `tweepy` (pip install)
- X developer app OAuth 1.0a keys from console.x.com
- Read+Write permissions on the app

## Error Handling

- Missing credentials → clear error message with setup instructions
- X API rate limit → show retry-after time
- Post fails → show error, don't lose the generated thread text
- Blog fetch fails → fall back to asking user to paste content
