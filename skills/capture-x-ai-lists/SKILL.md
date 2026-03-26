---
name: capture-x-ai-lists
description: Capture the last 1 hour of tweets from the two fixed X/Twitter lists (`https://x.com/i/lists/2013541376945013033` and `https://x.com/i/lists/1278784207641284609`) through `$agent-reach`'s Twitter/X channel and its `xreach` upstream CLI instead of the OpenClaw browser, inspect tweet images by calling the MCP `understand_image` tool through MCPorter, open only GitHub links and Article cards, use Reader first and then the OpenClaw browser for `x.com/i/article` pages when needed, and save hourly markdown records under `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/HH-00.md`. Use when asked to collect these AI lists into local markdown archives instead of writing a thematic summary.
---

# Capture X AI Lists

## Overview

Collect raw-but-complete tweet records from two fixed X lists and save them as hourly markdown under `/Users/yangyilin/docs/ai-list`. This skill is for capture and archiving, not for writing a digest or opinionated summary.

## Fixed Sources

- `AI-List`: `https://x.com/i/lists/2013541376945013033`
- `AI Leaders`: `https://x.com/i/lists/1278784207641284609`

Access both through `$agent-reach` and the `xreach` CLI. Do not use the OpenClaw browser for opening the X lists. If any later step truly requires a browser, use only the OpenClaw browser.

## Quick Start

1. Run `python3 scripts/prepare_output_path.py` to create the date directory if needed and get the target markdown path.
2. Use `$agent-reach`'s X/Twitter access path and `xreach list-tweets` against both fixed list URLs.
3. Capture only tweets from the last 60 minutes.
4. Use `xreach tweet` as the canonical expansion step for each kept tweet, so stored text is not limited to the preview returned by the list timeline.
5. Use MCPorter to call `MiniMax.understand_image` for tweet images.
6. Open only GitHub links and Article cards. For `x.com/i/article` pages, try Reader first to extract readable正文; if Reader still cannot recover the content, open the page with the OpenClaw browser and extract the article text there. Only record a failure field if both steps fail. Record other links without opening them.
7. Save the final markdown using the format in `references/output-format.md`.

## Workflow

### 1. Prepare the output path

- Use `scripts/prepare_output_path.py`.
- Default timezone is `Asia/Shanghai`.
- The output must be `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/HH-00.md`.
- If the date folder does not exist, create it first.
- If the hour file already exists, merge carefully and deduplicate by original tweet URL instead of blindly overwriting.

### 2. Open and scan the lists

- First follow `$agent-reach` guidance:
  - If `agent-reach` is installed, run `agent-reach doctor` and confirm the Twitter/X channel is usable.
  - If `agent-reach` itself is missing but `xreach` is present, proceed with `xreach` and note that the environment has only the upstream tool installed.
- Use `xreach list-tweets <list-url> --json -n 20` as the default entrypoint.
- Increase page count only when needed to cover the full last hour window.
- Stop once tweets are clearly older than 1 hour.
- Skip ads or non-tweet cards if the upstream tool surfaces them.

### 3. Apply the time filter

- Keep only tweets posted within the last 60 minutes relative to the current run time.
- Prefer the absolute `createdAt` value returned by `xreach`.
- Normalize it to `Asia/Shanghai` when comparing against the last-hour window.
- If nothing qualifies for a list, record that explicitly.

### 4. Extract each tweet completely

- Treat `xreach tweet https://x.com/<handle>/status/<id> --json` as the required per-tweet expansion step.
- If the list timeline text looks truncated, is a retweet stub, or contains unresolved `...`, inspect the single tweet before storing anything.
- Capture:
  - handle
  - display name
  - original tweet URL
  - fully read tweet content, rewritten into a faithful Chinese description
  - relevant links resolved from the tweet text
  - visible time string or normalized absolute time
- If a tweet quotes another tweet, preserve the quoted context in the `内容` line when it materially changes the meaning.
- Do not invent missing text from memory or from engagement replies.

### 5. Handle links

- Resolve any `https://t.co/...` links first.
- Use a HEAD/redirect-aware fetch such as `curl -I` or equivalent to find the final destination URL.
- Open GitHub links and summarize what the repository or project does.
- For `x.com/i/article/...` links or Article cards that only expand to a short link in `xreach`, run Reader against the final article URL before using any browser step.
- If Reader returns readable正文, summarize the article's main point from that text.
- If Reader still cannot recover the正文, open the same Article URL with the OpenClaw browser and extract the article text there.
- If the OpenClaw browser can recover the正文, summarize from that extracted text instead of marking failure.
- Only mark `Article 摘要` as failed after both Reader and the OpenClaw browser fail to recover usable正文.
- If a browser step is unavoidable elsewhere in the workflow, use only the OpenClaw browser.
- Do not open any other external links.
- Still record un-opened links in the markdown as plain URLs.
- If multiple qualifying links exist in one tweet, handle each of them.

### 6. Handle media

- If a tweet contains image(s), call `MiniMax.understand_image` through MCPorter and write a factual `图片` line.
- Preferred flow:
  - Use the image URL from `xreach` media metadata when `type` is `photo`.
  - Call MCPorter against `MiniMax.understand_image`.
  - Store a short factual description of what the image shows.
- If MCPorter is unavailable but image understanding is required, keep the tweet and mark the image field as failed instead of skipping it.
- If a tweet contains video or GIF but no inspectable still image, write `媒体：视频/GIF` and do not guess beyond the visible thumbnail.
- If image understanding fails, state that it failed and why. Do not omit the media.

### 7. Write the markdown

- Follow `references/output-format.md`.
- Keep the file factual and dense.
- Do not add a closing summary section.
- Do not translate handles, URLs, or repository names.

## Failure Rules

- If `xreach tweet` cannot return the kept tweet, mark the tweet as incomplete.
- If a `t.co` link cannot be resolved, record the short URL and note the failure.
- If an `x.com/i/article` page only exposes a short link or incomplete preview through `xreach`, try Reader on the final URL first.
- If Reader cannot extract usable正文 from the Article page, use the OpenClaw browser on the same URL before declaring failure.
- Only if both Reader and the OpenClaw browser cannot recover usable正文 should you record the URL and mark `Article 摘要` as failed.
- If GitHub or Article pages fail to open, record the URL and note the failure.
- If `mcporter` or `MiniMax.understand_image` is unavailable, record the image field as failed instead of omitting it.
- If list pagination or per-tweet state is ambiguous, prefer fewer complete records over many partial ones.
- Never claim that a link or image was inspected when it was not.

## Resources

- `scripts/prepare_output_path.py`: create the date directory and print the current hourly markdown path as JSON.
- `references/output-format.md`: required markdown structure and per-field rules.
- `references/agent-reach-twitter.md`: concrete `agent-reach` / `xreach` commands for this workflow.
