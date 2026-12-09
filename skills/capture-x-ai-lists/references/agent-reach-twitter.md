# Agent Reach Twitter Usage

Use `$agent-reach` as the access policy and `xreach` as the actual upstream Twitter/X tool.

## ⚠️ Authentication Required

**Critical**: `xreach` requires explicit auth tokens. It does NOT auto-read cookies from environment variables or browser. You MUST pass them directly:

```bash
# Set these from user Twitter cookies
TWITTER_AUTH_TOKEN="your_auth_token_here"
TWITTER_CT0="your_ct0_cookie_here"

# Pass tokens explicitly to every xreach command
xreach --auth-token "$TWITTER_AUTH_TOKEN" --ct0 "$TWITTER_CT0" list-tweets "https://x.com/i/lists/2013541376945013033" --json -n 20
```

The alternative `twitter` CLI (from twitter-cli package) can use environment variables directly:
```bash
export TWITTER_AUTH_TOKEN="..."
export TWITTER_CT0="..."
twitter list "https://x.com/i/lists/..." -n 20 --json
```

## Channel Check

Preferred:

```bash
agent-reach doctor
```

If `agent-reach` is unavailable but `xreach` exists, proceed with `xreach` and note the mismatch in the run log.

## List Timeline

```bash
xreach list-tweets "https://x.com/i/lists/2013541376945013033" --json -n 20
xreach list-tweets "https://x.com/i/lists/1278784207641284609" --json -n 20
```

Useful pagination options:

```bash
xreach list-tweets "<list-url>" --json -n 20 --max-pages 3
xreach list-tweets "<list-url>" --json -n 20 --cursor "<cursor>"
```

## Single Tweet Expansion

Use a per-tweet detail fetch before writing the record:

```bash
xreach tweet "https://x.com/<handle>/status/<id>" --json
```

Build the original URL as:

```text
https://x.com/<screenName>/status/<id>
```

## Link Resolution

`xreach` text may contain `t.co` short links. Resolve them before deciding whether the link is GitHub or an Article:

```bash
curl -I "https://t.co/xxxx"
```

If the final URL is:

- `github.com/...`: open and summarize
- `x.com/i/article/...` or another article page: run Reader against the final URL first; if Reader fails, open the same URL with the OpenClaw browser and summarize from the extracted正文
- anything else: record only, do not open

## Practical Notes

- `createdAt` is returned in an absolute timestamp; convert it to `Asia/Shanghai` for the 1-hour filter.
- If `xreach` only exposes a short link or incomplete preview for an Article card, resolve the final URL first and then let Reader try to recover the正文.
- If Reader fails on that Article page, the next step is to open the same URL with the OpenClaw browser and extract the正文 there; do not mark failure immediately after Reader.
- If a browser step is needed, use only the OpenClaw browser.
- `media` already includes image/video thumbnail URLs. When the media type is `photo`, pass the image URL to `MiniMax.understand_image` through MCPorter.
- Verified call shape in this environment:

```bash
mcporter call 'MiniMax.understand_image(prompt: "请用中文简洁描述这张图片里的主要内容，不要猜测看不见的信息。", image_source: "https://pbs.twimg.com/media/xxx.jpg")'
```

- If MCPorter or `MiniMax.understand_image` is unavailable, keep the tweet and mark image understanding as failed.
- `retweet` / `quote` flags are explicit in the JSON. Preserve that context in the final `内容` line when it affects meaning.
