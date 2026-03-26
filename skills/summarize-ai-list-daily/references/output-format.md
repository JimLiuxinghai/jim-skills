# Output Format

Write the summary to `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/daily.md`, where `YYYY-MM-DD` is yesterday in `Asia/Shanghai`.

The summary must be based on all markdown files in that folder except `daily.md`.

## Recommended structure

```md
# AI-List 日报（2026-03-22）

> 方法说明：已通读 2026-03-22 目录下全部 Markdown 文件（排除 daily.md）。跨源重复会提高置信度，但单点高质量内容同样可以入选。总结优先保留技术深度、架构设计、工程实践、工具测评与经验总结，只有真正无价值的 meme、空泛闲聊和无实质信息的热闹内容会被过滤。

## 核心判断

- 昨天最值得保留的信号是什么。
- 哪些变化对工程、产品或研究方向有持续价值。
- 哪些内容虽然只出现一次，但技术含量足够高，应该保留。

## 技术主线

### 1. 主题名称

用一到三段写清楚：
- 发生了什么
- 技术或工程上的意义
- 证据来源：`hubtoday.md`、`chrome-dev.md`、`14-00.md`

### 2. 主题名称

继续按同样方式写，不要为了凑数保留弱内容。

## 高价值单点

### 单点 1

记录那些没有形成全天主线、但技术信息密度很高的内容，例如：
- 一篇有机制拆解的工程文章
- 一个讲清架构取舍的工具评测
- 一段有实际经验的工作流总结

写清它为什么值得保留，以及来自哪些文件。

## 工程启发

- 提炼 3-5 条可执行经验。
- 重点写工作流、评测方法、架构取舍、工具使用方式、系统约束。

## 噪音过滤

只简短记录真正被排除的低价值内容类型，例如：
- 纯 meme
- 没有信息量的感叹
- 没有机制、没有证据、没有落地含义的热闹转发

## 结论

用一个短段落收束当天最重要的技术判断。
```

## Fallback for a low-signal day

If the day is weak, still write `daily.md`, but be explicit:

```md
## 核心判断

昨天真正值得保留的内容不多，高价值信息主要集中在 1-2 个技术点，其余多数为低信号讨论或重复转发。
```

Do not inflate weak material into fake trends.
