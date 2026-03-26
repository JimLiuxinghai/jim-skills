---
name: summarize-ai-list-daily
description: Summarize all markdown files under yesterday's /Users/yangyilin/docs/ai-list/YYYY-MM-DD folder into daily.md. Use when asked to produce a daily AI/news summary from the ai-list archive with priority on technical depth, architecture, engineering practice, tool evaluation, and other high-signal content, including strong single-source items.
---

# Summarize AI-List Daily

## Overview

Produce `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/daily.md` from the previous day's ai-list archive. Read all markdown sources in that folder except `daily.md`, prefer technically deep material over popularity, and keep high-quality single-source content even when it is not repeated elsewhere.

## Quick Start

1. Run `python3 scripts/prepare_daily_summary.py` to locate yesterday's folder and list candidate markdown inputs.
2. Read every markdown file in that folder except `daily.md`.
3. Treat `_all_sources_merged.md` as a navigation aid only. Do not let it double-count evidence already present in hourly or named source files.
4. Write `daily.md` into the same folder using the structure in `references/output-format.md`.
5. Use `references/selection-rubric.md` for inclusion and noise-filter decisions.

## Workflow

### 1. Resolve the target folder and inputs

- Default to yesterday in `Asia/Shanghai`.
- Target folder pattern: `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`.
- Output file: `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/daily.md`.
- Inputs are all `.md` files in that folder except `daily.md`.
- If `_all_sources_merged.md` exists, use it to find candidate themes quickly, but validate conclusions against the underlying source files before writing them.

### 2. Read sources with the right weighting

- Read all markdown inputs, but do not weight them equally.
- Give extra attention to named source files that usually contain curated or official material, such as:
  - `hubtoday.md`
  - `chrome-dev.md`
  - `openai-blog.md`
  - `claude-blog.md`
  - `clawfeed.md`
  - `horizon.md`
  - `latent.md`
  - `notion-yesterday.md`
  - `wechat.md`
  - `xhs.md`
- Use hourly files like `00-00.md` through `23-00.md` to recover context, verify timing, and surface technical items that curated sources missed.

### 3. Apply the selection rubric

- Prioritize technical depth:
  - System design
  - Architecture choices
  - Engineering workflows
  - Code or architecture explanations
  - Tool evaluations
  - Operational lessons
  - Security or infrastructure implications
- Do not require cross-source repetition for inclusion. A single source is enough when it contains unusually clear mechanism, evidence, or practical value.
- Use a narrow noise filter. Only drop items that are genuinely low value, such as memes, empty reactions, vague hype, or casual chatter without technical or decision-making signal.
- Use a broad keep filter. Keep technical principles, code walkthroughs, architecture解读, benchmark or tool review content, field notes, and经验总结 even when the content is niche.

### 4. Synthesize instead of reciting

- Cluster the day into 3-6 high-signal themes based on technical substance, not popularity.
- Separate structural themes from valuable single points. If the day only has one or two truly good items, say that directly instead of inflating weak material.
- For each major item, explain:
  - What happened
  - Why it matters technically or operationally
  - Which source files support it
- Prefer clear judgment over exhaustive enumeration.

### 5. Write `daily.md`

- Follow `references/output-format.md`.
- Start with a short method note that explicitly says:
  - all markdown files in the folder were reviewed
  - `daily.md` itself was excluded
  - cross-source repetition increases confidence but is not required for inclusion
- Mention source file names inline when they materially support a claim.
- Overwrite any existing `daily.md` in the target folder with the new summary.

### 6. Final verification

- Confirm the summary only relies on files from the same target folder.
- Confirm major judgments match the actual evidence in the source files.
- Confirm low-signal items were filtered for lack of substance, not merely for lacking repetition.
- Confirm `daily.md` exists in the yesterday folder after writing.

## Resources

- `scripts/prepare_daily_summary.py`: resolve yesterday's folder and print an ordered manifest of markdown inputs.
- `references/output-format.md`: target structure for `daily.md`.
- `references/selection-rubric.md`: inclusion, prioritization, and noise-filter rules.
