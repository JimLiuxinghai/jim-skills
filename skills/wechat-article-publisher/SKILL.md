---
name: wechat-article-publisher
description: 核实资料、撰写和配图。按用户授权保存微信公众号草稿并同步 ai.concitech。
---

## Overview

站点仓库是 `/Users/yangyilin/project/concitech-all/concitech-ai-daily`。编辑判断见该仓库的 `AGENTS.md`。本地稿件保存到 `~/.hermes/drafts/<slug>.md`，配图保存到 `imgs/<slug>/`，作者 JimLiu。图像服务于事实解释和读者理解，人工核对标签与来源。

## Quick Start

在站点仓库中运行脚本。起草前记录具体读者、已知内容、待读问题、一句主张和独有材料。把 JSON 简报与配图同存，字段以 `article-brief.mjs` 为准。运行 `npm run brief:article -- BRIEF.json`。定稿时复核可移到任何同题文章的段落，引用作者亲历时注明归属。文章准备使用 `npm run prepare:article -- DRAFT.md --category ID --brief BRIEF.json`。引用观察指标或复述操作流程时，用 `--evidence FILE` 校验来源、适用范围、限定条件和步骤。生产检查使用 `npm run build`。

“写一篇”只交稿。“发布”按你的默认方式创建微信草稿并同步网站。微信新草稿使用 `npm run --silent wechat:draft -- DRAFT.md --brief BRIEF.json`，更新沿用现有草稿 ID。保存媒体 ID 并回读草稿。站点只提交本稿件及配图，HTTP 核验正文与图片后报告上线。两端分别结算。微信群发需要单独的明确要求。

## Resources

证据格式见站点仓库 `scripts` 目录中的 `article-evidence.mjs`。微信草稿命令依赖 Bun 和本机的 `baoyu-post-to-wechat` 技能。
