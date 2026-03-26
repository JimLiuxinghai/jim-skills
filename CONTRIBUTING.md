# Contributing

## 目标

这个仓库收纳的是可直接复用的技能目录，不是零散提示词备份。每个 skill 都应当具备明确用途、清晰入口、稳定依赖和可验证结构。

## 最小目录要求

每个新 skill 至少包含以下文件：

```text
skills/<skill-name>/
├── SKILL.md
└── agents/
    └── openai.yaml
```

常见的辅助目录：

- `scripts/`: 负责落地执行的脚本。
- `references/`: 输出格式、选择标准、外部命令说明等。

## SKILL.md 规范

- 顶部必须是 YAML frontmatter。
- 至少包含：
  - `name`
  - `description`
- `name` 必须与目录名一致。
- 建议保留这些章节：
  - `## Overview`
  - `## Quick Start`
  - `## Workflow`
  - `## Resources`
- 文档里引用的相对路径必须实际存在。

## agents/openai.yaml 规范

至少声明：

- `interface.display_name`
- `interface.short_description`
- `interface.default_prompt`

字段应简短明确，默认提示词要能直接触发正确 skill，而不是泛泛而谈。

## 编写原则

- 优先写确定性流程，不要把关键步骤留给临场猜测。
- 如果 skill 依赖绝对路径、时区、固定 URL、外部 CLI 或 MCP，必须在 `SKILL.md` 中显式写出。
- `references/` 用来承载稳定规则，不要把大段结构说明反复复制到脚本里。
- `scripts/` 尽量使用标准库，降低迁移成本。

## 提交前检查

提交前运行：

```bash
python3 scripts/validate_skills.py
```

如果你新增了 skill，建议同步更新 [README.md](/Users/yangyilin/project/jim-skills/README.md) 的技能列表。
