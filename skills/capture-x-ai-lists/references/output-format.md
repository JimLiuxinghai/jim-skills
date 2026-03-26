# Output Format

Use this structure for every hourly file.

```markdown
# X AI Lists 小时记录（{{date}} {{hour}}:00 Asia/Shanghai）

- 采集时间：{{run_time}}
- 采集范围：最近 1 小时
- 输出文件：{{file_path}}

## AI-List

1. **@dotey** (宝玉)
   - 原始链接：https://x.com/dotey/status/2034320225533845778
   - 内容：基于完整展开后的推文，用中文写成 1-3 句，保留产品名、动作、版本、数字、结论等关键信息。
   - 链接：https://github.com/emin-ozata/lazy-video-clipper
   - GitHub 摘要：一个终端运行的开源视频剪辑工具，支持标记起始时间点并导出可控制宽高比的剪辑片段。
   - 图片：终端界面截图，展示通过命令行选择片段并导出视频的流程。
   - 时间：43分钟前

## AI Leaders

1. **@example** (Example Name)
   - 原始链接：https://x.com/example/status/123
   - 内容：...
   - Article 链接：https://example.com/post
   - Article 摘要：优先基于 Reader 提取到的正文整理；如果 Reader 失败，则改为基于 OpenClaw 浏览器提取到的正文，概括文章的核心观点、结论或发布信息。
   - 时间：12分钟前
```

## Field Rules

- `内容`:
  - 必须基于完整展开后的推文。
  - 允许整理成更顺的中文，但不能丢掉核心信息。
  - 如果推文本身是中文，优先保留原有表达的关键术语。
- `链接`:
  - 记录推文中出现的外链。
  - 只有 GitHub 和 Article 可以打开查看。
  - 其他链接只记录，不打开。
- `GitHub 摘要`:
  - 说明仓库/项目是什么、核心用途是什么。
- `Article 摘要`:
  - 对 `x.com/i/article` 或 Article card，优先基于 Reader 提取到的正文来写。
  - 如果 Reader 没拿到可用正文，必须改用 OpenClaw 浏览器打开同一链接并提取正文后再写。
  - 用 1-3 句概括文章核心信息。
  - 只有 Reader 和 OpenClaw 浏览器都没拿到可用正文时，才明确写失败原因，不要留空也不要猜。
- `图片`:
  - 使用 MCPorter 调用 `MiniMax.understand_image` 识别后填写。
  - 多张图片可以合并成一个精简描述。
- `时间`:
  - 优先写 X 上可见的相对时间，例如 `43分钟前`、`18m`。
  - 如果只拿到绝对时间，写成带时区的绝对时间。

## Empty Sections

If a list has no qualifying tweets, write:

```markdown
## AI-List

- 最近 1 小时无新推文。
```

Do the same for `AI Leaders` when needed.

## Incomplete Records

If any required enrichment fails, keep the tweet and mark the field explicitly:

```markdown
- GitHub 摘要：抓取失败（仓库页面打开失败）
- Article 摘要：抓取失败（Reader 与 OpenClaw 浏览器都未提取到可用正文）
- 图片：识别失败（mcporter 或 MiniMax.understand_image 不可用）
```
