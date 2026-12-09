# jim-skills

一组面向本地自动化工作流的技能仓库集合。当前内容主要围绕 AI 信息采集、归档和摘要，目标是把每个 skill 做成可发现、可复用、可维护的独立单元。

## 当前 Skills

| Skill | 用途 | 主要输出 |
| --- | --- | --- |
| `capture-hubtoday-chrome-dev` | 抓取 HubToday 及 Chrome Developers / OpenAI / Claude 博客更新 | `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/*.md` |
| `capture-x-ai-lists` | 抓取两个固定 X Lists 最近 1 小时内容并按小时归档 | `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/HH-00.md` |
| `summarize-ai-list-daily` | 汇总昨日 `ai-list` 目录下全部 Markdown 为 `daily.md` | `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/daily.md` |
| [`wechat-article-publisher`](skills/wechat-article-publisher/SKILL.md) | 核实资料、撰写配图，按授权保存微信草稿并同步 ai.concitech | 本地 Markdown、微信公众号草稿、站点长文 |

## 目录结构

```text
jim-skills/
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── agents/
│       │   └── openai.yaml
│       ├── scripts/
│       └── references/
├── scripts/
│   └── validate_skills.py
├── templates/
│   └── skill/
└── .github/
    └── workflows/
```

## 使用约定

- 每个 skill 独立成目录，目录名使用 kebab-case。
- `SKILL.md` 必须包含 YAML frontmatter，至少声明 `name` 和 `description`。
- `SKILL.md` 中引用的 `scripts/`、`references/`、`agents/` 文件必须真实存在。
- `agents/openai.yaml` 统一声明展示名、短描述和默认提示词。
- 技能若依赖固定本地路径或外部工具，要求在文档中写清楚，不靠隐式约定。

## 本地校验

```bash
python3 scripts/validate_skills.py
```

这个校验会检查：

- 每个 `skills/<name>/` 是否有 `SKILL.md`
- frontmatter 是否完整，`name` 是否与目录一致
- `SKILL.md` 中引用的相对路径是否存在
- `agents/openai.yaml` 是否包含最基本的接口字段

## 新增 Skill

1. 复制 [templates/skill](/Users/yangyilin/project/jim-skills/templates/skill)。
2. 将目录重命名为目标 skill 名称。
3. 完成 `SKILL.md`、`agents/openai.yaml` 以及需要的脚本和参考文件。
4. 运行校验脚本，确保目录结构和引用完整。

更细的编写规范见 [CONTRIBUTING.md](/Users/yangyilin/project/jim-skills/CONTRIBUTING.md)。
