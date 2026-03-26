---
name: capture-hubtoday-chrome-dev
description: Capture the current HubToday AI资讯 page from https://ai.hubtoday.app/ and yesterday's Chrome Developers, OpenAI, and Claude blog updates, then save them to /Users/yangyilin/docs/ai-list/YYYY-MM-DD/hubtoday.md, chrome-dev.md, openai-blog.md, and claude-blog.md, where YYYY-MM-DD is yesterday in Asia/Shanghai. Use when asked to archive AI news and developer blog updates into the local ai-list daily folder.
---

# Capture HubToday Chrome Dev OpenAI Claude

## Overview

Archive the current day's HubToday AI资讯, plus yesterday's Chrome Developers Blog, OpenAI Blog, and Claude Blog updates, into the fixed daily folder under `/Users/yangyilin/docs/ai-list`. Use `$agent-reach`'s web/RSS path instead of browser automation.

## Quick Start

1. If the environment is new or failing, run `agent-reach doctor`.
2. Run `python3 scripts/capture_daily_sources.py`.
3. Use `--date YYYY-MM-DD` to rerun a historical archive date, or `--root /tmp/...` for a dry verification outside the real archive tree.
4. Inspect the output using `references/output-format.md`.

## Workflow

### 1. Resolve the target date and output paths

- Default the archive date to yesterday in `Asia/Shanghai`.
- Create `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/` if it does not exist.
- Write exactly four files into that archive date folder:
  - `hubtoday.md`
  - `chrome-dev.md`
  - `openai-blog.md`
  - `claude-blog.md`

### 2. Capture HubToday

- Read `https://ai.hubtoday.app/` through `$agent-reach`'s web path and parse the left sidebar entries shaped like `MM-DD AI资讯`.
- For HubToday only, derive the article date as `archive_date + 1 day`. Example: a run on `2026-03-23` writes to `/Users/yangyilin/docs/ai-list/2026-03-22/hubtoday.md` but captures the `2026-03-23` AI资讯 article.
- Prefer the sidebar entry whose date matches that derived article date.
- If the expected article date is missing from the sidebar but newer or older entries exist, fall back to the current latest sidebar entry and record the mismatch explicitly in the markdown instead of failing silently.
- Open the chosen article through the same Reader path.
- Keep only the body between `今日摘要` and `AI资讯日报多渠道`.
- Preserve the article markdown structure instead of rewriting it into a short summary.

### 3. Capture Chrome Developers Blog

- Treat `https://developer.chrome.com/blog?authuser=1&hl=en` as the landing source.
- Use the official RSS feed `https://developer.chrome.com/static/blog/feed.xml` to filter posts whose publish date equals yesterday's archive date in `Asia/Shanghai`.
- For each matched post, fetch the full article through the Reader path and store the body markdown under its own heading.
- Always write `chrome-dev.md` into `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`, where `YYYY-MM-DD` is yesterday's date.
- If no post matches the archive date, still write `chrome-dev.md` and mark it as `存档日期无新发布`.

### 4. Capture OpenAI Blog

- Use the official RSS feed `https://openai.com/blog/rss.xml` to filter posts whose publish date equals yesterday's archive date in `Asia/Shanghai`.
- For each matched post, fetch the full article through the Reader path and store the body markdown under its own heading.
- Always write `openai-blog.md` into `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`, where `YYYY-MM-DD` is yesterday's date.
- If no post matches the archive date, still write `openai-blog.md` and mark it as `存档日期无新发布`.

### 5. Capture Claude Blog

- Use the official RSS feed `https://www.anthropic.com/blog/rss.xml` to filter posts whose publish date equals yesterday's archive date in `Asia/Shanghai`.
- For each matched post, fetch the full article through the Reader path and store the body markdown under its own heading.
- Always write `claude-blog.md` into `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`, where `YYYY-MM-DD` is yesterday's date.
- If no post matches the archive date, still write `claude-blog.md` and mark it as `存档日期无新发布`.

### 6. Failure handling

- Never skip a file silently. Even on failure, write a markdown file that records the reason.
- Treat `HubToday` date mismatch as a recoverable condition, but always record the archive date, the requested article date, and the actual captured article date.
- Treat blog having zero matched posts as a normal empty result, not a failure.
- Do not switch to browser automation for this workflow unless the user explicitly changes the requirement.

## Resources

- `scripts/capture_daily_sources.py`: fetch all sources, create the target directory, and write all four markdown files.
- `references/output-format.md`: expected markdown structure for success, empty, and failure cases.
