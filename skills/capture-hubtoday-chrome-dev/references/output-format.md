# Output Format

This skill always writes four files under `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`. `HubToday` is special: it is stored in yesterday's folder, but it captures the next calendar day's AI资讯 article.

## `hubtoday.md`

Successful capture:

```md
# HubToday

存档日期：2026-03-22
抓取目标文章日期：2026-03-23
实际文章日期：2026-03-23
来源首页：https://ai.hubtoday.app/
来源文章：https://ai.hubtoday.app/2026-03/2026-03-23/
状态：成功

## 正文

## **今日摘要**
...
```

Date mismatch fallback:

```md
# HubToday

存档日期：2026-03-22
抓取目标文章日期：2026-03-23
实际文章日期：2026-03-22
来源首页：https://ai.hubtoday.app/
来源文章：https://ai.hubtoday.app/2026-03/2026-03-22/
状态：成功
说明：抓取目标文章日期未出现在左侧导航，已抓取当前最新可用 AI资讯。

## 正文
```

Failure:

```md
# HubToday

存档日期：2026-03-22
抓取目标文章日期：2026-03-23
来源首页：https://ai.hubtoday.app/
状态：获取失败
原因：Reader 未返回可解析的侧栏链接
```

## `chrome-dev.md`

Matched posts:

```md
# Chrome Developers Blog

存档日期：2026-03-19
来源首页：https://developer.chrome.com/blog?authuser=1&hl=en
来源 RSS：https://developer.chrome.com/static/blog/feed.xml
状态：成功
篇数：1

## Enter video Picture-in-Picture automatically on more sites

发布时间：2026-03-19
链接：https://developer.chrome.com/blog/example?hl=en
RSS 摘要：...

Published: March 19, 2026
...
```

No post on the target day:

```md
# Chrome Developers Blog

存档日期：2026-03-19
来源首页：https://developer.chrome.com/blog?authuser=1&hl=en
来源 RSS：https://developer.chrome.com/static/blog/feed.xml
状态：存档日期无新发布
篇数：0
```

Failure:

```md
# Chrome Developers Blog

存档日期：2026-03-19
来源首页：https://developer.chrome.com/blog?authuser=1&hl=en
来源 RSS：https://developer.chrome.com/static/blog/feed.xml
状态：获取失败
原因：RSS 解析失败
```

`openai-blog.md` and `claude-blog.md` follow the same convention as `chrome-dev.md`: they filter yesterday's posts, then write the results into `/Users/yangyilin/docs/ai-list/YYYY-MM-DD/`, where `YYYY-MM-DD` is yesterday's date.
