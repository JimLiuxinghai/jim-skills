#!/usr/bin/env python3
"""
Capture HubToday, Chrome Developers Blog, OpenAI Blog, and Claude Blog into the daily ai-list folder.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HUBTODAY_HOME = "https://ai.hubtoday.app/"
CHROME_BLOG_HOME = "https://developer.chrome.com/blog?authuser=1&hl=en"
CHROME_BLOG_RSS = "https://developer.chrome.com/static/blog/feed.xml"
OPENAI_BLOG_RSS = "https://openai.com/news/rss.xml"
CLAUDE_BLOG_HOME = "https://www.anthropic.com/blog"
DEFAULT_ROOT = "/Users/yangyilin/docs/ai-list"
DEFAULT_TIMEZONE = "Asia/Shanghai"
REQUEST_TIMEOUT = 30


@dataclass
class HubTodayResult:
    status: str
    archive_date: str
    requested_article_date: str
    home_url: str
    article_url: str | None = None
    actual_date: str | None = None
    note: str | None = None
    reason: str | None = None
    body: str | None = None


@dataclass
class BlogPost:
    title: str
    link: str
    published_date: str
    description: str
    body: str


@dataclass
class ChromeResult:
    status: str
    archive_date: str
    home_url: str
    rss_url: str
    posts: list[BlogPost]
    reason: str | None = None


@dataclass
class OpenAIResult:
    status: str
    archive_date: str
    rss_url: str
    posts: list[BlogPost]
    reason: str | None = None


@dataclass
class ClaudeResult:
    status: str
    archive_date: str
    rss_url: str
    posts: list[BlogPost]
    reason: str | None = None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Capture HubToday and blog updates into the ai-list daily archive folder."
    )
    parser.add_argument("--root", default=DEFAULT_ROOT, help="Output root directory.")
    parser.add_argument(
        "--timezone",
        default=DEFAULT_TIMEZONE,
        help="IANA timezone used for yesterday/date comparisons.",
    )
    parser.add_argument(
        "--date",
        help="Archive date in YYYY-MM-DD. Defaults to yesterday in the selected timezone.",
    )
    parser.add_argument(
        "--now",
        help="Override current time with an ISO8601 timestamp for reproducible tests.",
    )
    return parser.parse_args()


def resolve_archive_date(date_arg: str | None, now_arg: str | None, tz: ZoneInfo) -> date:
    if date_arg:
        return date.fromisoformat(date_arg)

    now = datetime.now(tz)
    if now_arg:
        parsed = datetime.fromisoformat(now_arg)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=tz)
        now = parsed.astimezone(tz)

    return now.date() - timedelta(days=1)


def build_reader_url(url: str) -> str:
    if "://" not in url:
        raise ValueError(f"Unsupported URL without scheme: {url}")
    return "https://r.jina.ai/http://" + url.split("://", 1)[1]


def fetch_text(url: str, accept: str = "text/markdown, text/plain;q=0.9,*/*;q=0.8") -> str:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; capture-daily-sources/1.0)",
            "Accept": accept,
        },
    )
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def fetch_reader_markdown(url: str) -> str:
    return strip_reader_preamble(fetch_text(build_reader_url(url)))


def strip_reader_preamble(text: str) -> str:
    marker = "Markdown Content:\n"
    if marker in text:
        return text.split(marker, 1)[1].strip()
    return text.strip()


def normalize_hubtoday_url(url: str) -> str:
    if url.startswith("http://ai.hubtoday.app/"):
        return "https://ai.hubtoday.app/" + url.removeprefix("http://ai.hubtoday.app/")
    return url


def parse_hubtoday_sidebar(markdown: str) -> list[tuple[date, str]]:
    matches = re.findall(r"\[(\d{2})-(\d{2}) AI资讯\]\((https?://[^)]+)\)", markdown)
    entries: list[tuple[date, str]] = []
    seen: set[str] = set()
    for _month_text, _day_text, url in matches:
        url = normalize_hubtoday_url(url)
        if url in seen:
            continue
        seen.add(url)
        url_match = re.search(r"/(\d{4})-(\d{2})/(\d{4})-(\d{2})-(\d{2})/?$", url)
        if not url_match:
            continue
        year_text, month_text, full_year_text, full_month_text, day_text = url_match.groups()
        if year_text != full_year_text or month_text != full_month_text:
            continue
        entries.append((date(int(full_year_text), int(full_month_text), int(day_text)), url))
    entries.sort(key=lambda item: item[0], reverse=True)
    return entries


def extract_hubtoday_body(markdown: str) -> str:
    start_match = re.search(r"^##\s+\*{0,2}今日摘要\*{0,2}.*$", markdown, re.MULTILINE)
    if not start_match:
        raise ValueError("未找到「今日摘要」正文起点")

    end_match = re.search(
        r"^##\s+\*{0,2}AI资讯日报多渠道\*{0,2}.*$", markdown, re.MULTILINE
    )
    end_index = end_match.start() if end_match else len(markdown)
    body = markdown[start_match.start() : end_index].strip()
    if not body:
        raise ValueError("HubToday 正文为空")
    return body


def capture_hubtoday(archive_date: date) -> HubTodayResult:
    archive_text = archive_date.isoformat()
    requested_article_date = archive_date + timedelta(days=1)
    requested_text = requested_article_date.isoformat()
    try:
        home_markdown = fetch_reader_markdown(HUBTODAY_HOME)
        entries = parse_hubtoday_sidebar(home_markdown)
        if not entries:
            raise ValueError("Reader 未返回可解析的侧栏链接")

        article_date, article_url = next(
            (
                (entry_date, entry_url)
                for entry_date, entry_url in entries
                if entry_date == requested_article_date
            ),
            entries[0],
        )
        note = None
        if article_date != requested_article_date:
            note = "抓取目标文章日期未出现在左侧导航，已抓取当前最新可用 AI资讯。"

        article_markdown = fetch_reader_markdown(article_url)
        body = extract_hubtoday_body(article_markdown)
        return HubTodayResult(
            status="success",
            archive_date=archive_text,
            requested_article_date=requested_text,
            home_url=HUBTODAY_HOME,
            article_url=article_url,
            actual_date=article_date.isoformat(),
            note=note,
            body=body,
        )
    except Exception as exc:  # noqa: BLE001
        return HubTodayResult(
            status="failure",
            archive_date=archive_text,
            requested_article_date=requested_text,
            home_url=HUBTODAY_HOME,
            reason=str(exc),
        )


def parse_rss_items(xml_text: str, tz: ZoneInfo) -> list[tuple[date, str, str, str]]:
    root = ET.fromstring(xml_text)
    items = root.findall("./channel/item")
    results: list[tuple[date, str, str, str]] = []
    for item in items:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date_text = (item.findtext("pubDate") or "").strip()
        description = (item.findtext("description") or "").strip()
        if not title or not link or not pub_date_text:
            continue
        published = parsedate_to_datetime(pub_date_text).astimezone(tz).date()
        results.append((published, title, link, description))
    return results


def capture_chrome_blog(archive_date: date, tz: ZoneInfo) -> ChromeResult:
    archive_text = archive_date.isoformat()
    try:
        # Touch the landing page first so the workflow still starts from the requested source.
        fetch_reader_markdown(CHROME_BLOG_HOME)
        rss_text = fetch_text(CHROME_BLOG_RSS, accept="application/xml, text/xml;q=0.9,*/*;q=0.8")
        items = parse_rss_items(rss_text, tz)
        matched_items = [item for item in items if item[0] == archive_date]
        posts: list[BlogPost] = []
        for published, title, link, description in matched_items:
            body = fetch_reader_markdown(link)
            posts.append(
                BlogPost(
                    title=title,
                    link=link,
                    published_date=published.isoformat(),
                    description=description,
                    body=body,
                )
            )

        status = "success" if posts else "empty"
        return ChromeResult(
            status=status,
            archive_date=archive_text,
            home_url=CHROME_BLOG_HOME,
            rss_url=CHROME_BLOG_RSS,
            posts=posts,
        )
    except (ET.ParseError, urllib.error.URLError, ValueError) as exc:
        return ChromeResult(
            status="failure",
            archive_date=archive_text,
            home_url=CHROME_BLOG_HOME,
            rss_url=CHROME_BLOG_RSS,
            posts=[],
            reason=str(exc),
        )


def capture_openai_blog(archive_date: date, tz: ZoneInfo) -> OpenAIResult:
    archive_text = archive_date.isoformat()
    try:
        rss_text = fetch_text(OPENAI_BLOG_RSS, accept="application/xml, text/xml;q=0.9,*/*;q=0.8")
        items = parse_rss_items(rss_text, tz)
        matched_items = [item for item in items if item[0] == archive_date]
        posts: list[BlogPost] = []
        for published, title, link, description in matched_items:
            body = fetch_reader_markdown(link)
            posts.append(
                BlogPost(
                    title=title,
                    link=link,
                    published_date=published.isoformat(),
                    description=description,
                    body=body,
                )
            )

        status = "success" if posts else "empty"
        return OpenAIResult(
            status=status,
            archive_date=archive_text,
            rss_url=OPENAI_BLOG_RSS,
            posts=posts,
        )
    except (ET.ParseError, urllib.error.URLError, ValueError) as exc:
        return OpenAIResult(
            status="failure",
            archive_date=archive_text,
            rss_url=OPENAI_BLOG_RSS,
            posts=[],
            reason=str(exc),
        )


def parse_claude_blog_links(markdown: str, tz: ZoneInfo) -> list[tuple[date, str, str]]:
    """Parse Claude blog index page to extract article links with dates."""
    # Pattern: [Mar 18, 2026 Announcements] [Title](URL) or just [Title](URL)
    pattern = r'\[(\w{3})\s+(\d{1,2}),\s+(\d{4})\s+([^\]]+)\]\[([^\]]+)\]\(([^)]+)\)'
    matches = re.findall(pattern, markdown)
    results: list[tuple[date, str, str]] = []
    month_map = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                 'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
    for month_text, day_text, year_text, category, title, url in matches:
        if month_text not in month_map:
            continue
        try:
            pub_date = date(int(year_text), month_map[month_text], int(day_text))
            full_url = "https://www.anthropic.com" + url if url.startswith("/") else url
            results.append((pub_date, title, full_url))
        except ValueError:
            continue
    return results


def capture_claude_blog(archive_date: date, tz: ZoneInfo) -> ClaudeResult:
    archive_text = archive_date.isoformat()
    try:
        blog_markdown = fetch_reader_markdown(CLAUDE_BLOG_HOME)
        items = parse_claude_blog_links(blog_markdown, tz)
        matched_items = [item for item in items if item[0] == archive_date]
        posts: list[BlogPost] = []
        for published, title, link in matched_items:
            body = fetch_reader_markdown(link)
            posts.append(
                BlogPost(
                    title=title,
                    link=link,
                    published_date=published.isoformat(),
                    description="",
                    body=body,
                )
            )

        status = "success" if posts else "empty"
        return ClaudeResult(
            status=status,
            archive_date=archive_text,
            rss_url=CLAUDE_BLOG_HOME,
            posts=posts,
        )
    except Exception as exc:
        return ClaudeResult(
            status="failure",
            archive_date=archive_text,
            rss_url=CLAUDE_BLOG_HOME,
            posts=[],
            reason=str(exc),
        )


def render_hubtoday(result: HubTodayResult) -> str:
    lines = [
        "# HubToday",
        "",
        f"存档日期：{result.archive_date}",
        f"抓取目标文章日期：{result.requested_article_date}",
        f"来源首页：{result.home_url}",
    ]
    if result.article_url:
        lines.append(f"来源文章：{result.article_url}")
    if result.actual_date:
        lines.append(f"实际文章日期：{result.actual_date}")

    if result.status == "success":
        lines.append("状态：成功")
        if result.note:
            lines.append(f"说明：{result.note}")
        lines.extend(["", "## 正文", "", result.body or ""])
        return "\n".join(lines).strip() + "\n"

    lines.append("状态：获取失败")
    lines.append(f"原因：{result.reason or '未知错误'}")
    return "\n".join(lines).strip() + "\n"


def render_chrome(result: ChromeResult) -> str:
    lines = [
        "# Chrome Developers Blog",
        "",
        f"存档日期：{result.archive_date}",
        f"来源首页：{result.home_url}",
        f"来源 RSS：{result.rss_url}",
    ]

    if result.status == "success":
        lines.append("状态：成功")
        lines.append(f"篇数：{len(result.posts)}")
        for post in result.posts:
            lines.extend(
                [
                    "",
                    f"## {post.title}",
                    "",
                    f"发布时间：{post.published_date}",
                    f"链接：{post.link}",
                    f"RSS 摘要：{post.description}",
                    "",
                    post.body.strip(),
                ]
            )
        return "\n".join(lines).strip() + "\n"

    if result.status == "empty":
        lines.append("状态：存档日期无新发布")
        lines.append("篇数：0")
        return "\n".join(lines).strip() + "\n"

    lines.append("状态：获取失败")
    lines.append(f"原因：{result.reason or '未知错误'}")
    return "\n".join(lines).strip() + "\n"


def render_openai(result: OpenAIResult) -> str:
    lines = [
        "# OpenAI Blog",
        "",
        f"存档日期：{result.archive_date}",
        f"来源 RSS：{result.rss_url}",
    ]

    if result.status == "success":
        lines.append("状态：成功")
        lines.append(f"篇数：{len(result.posts)}")
        for post in result.posts:
            lines.extend(
                [
                    "",
                    f"## {post.title}",
                    "",
                    f"发布时间：{post.published_date}",
                    f"链接：{post.link}",
                    f"RSS 摘要：{post.description}",
                    "",
                    post.body.strip(),
                ]
            )
        return "\n".join(lines).strip() + "\n"

    if result.status == "empty":
        lines.append("状态：存档日期无新发布")
        lines.append("篇数：0")
        return "\n".join(lines).strip() + "\n"

    lines.append("状态：获取失败")
    lines.append(f"原因：{result.reason or '未知错误'}")
    return "\n".join(lines).strip() + "\n"


def render_claude(result: ClaudeResult) -> str:
    lines = [
        "# Claude Blog",
        "",
        f"存档日期：{result.archive_date}",
        f"来源首页：{result.rss_url}",
    ]

    if result.status == "success":
        lines.append("状态：成功")
        lines.append(f"篇数：{len(result.posts)}")
        for post in result.posts:
            lines.extend(
                [
                    "",
                    f"## {post.title}",
                    "",
                    f"发布时间：{post.published_date}",
                    f"链接：{post.link}",
                    "",
                    post.body.strip(),
                ]
            )
        return "\n".join(lines).strip() + "\n"

    if result.status == "empty":
        lines.append("状态：存档日期无新发布")
        lines.append("篇数：0")
        return "\n".join(lines).strip() + "\n"

    lines.append("状态：获取失败")
    lines.append(f"原因：{result.reason or '未知错误'}")
    return "\n".join(lines).strip() + "\n"


def main() -> int:
    args = parse_args()
    tz = ZoneInfo(args.timezone)
    archive_date = resolve_archive_date(args.date, args.now, tz)
    target_dir = Path(args.root) / archive_date.isoformat()
    target_dir.mkdir(parents=True, exist_ok=True)

    hubtoday_result = capture_hubtoday(archive_date)
    chrome_result = capture_chrome_blog(archive_date, tz)
    openai_result = capture_openai_blog(archive_date, tz)
    claude_result = capture_claude_blog(archive_date, tz)

    hubtoday_path = target_dir / "hubtoday.md"
    chrome_path = target_dir / "chrome-dev.md"
    openai_path = target_dir / "openai-blog.md"
    claude_path = target_dir / "claude-blog.md"

    hubtoday_path.write_text(render_hubtoday(hubtoday_result), encoding="utf-8")
    chrome_path.write_text(render_chrome(chrome_result), encoding="utf-8")
    openai_path.write_text(render_openai(openai_result), encoding="utf-8")
    claude_path.write_text(render_claude(claude_result), encoding="utf-8")

    summary = {
        "date": archive_date.isoformat(),
        "hubtoday": {
            "path": str(hubtoday_path),
            "status": hubtoday_result.status,
            "requested_article_date": hubtoday_result.requested_article_date,
            "actual_date": hubtoday_result.actual_date,
        },
        "chrome_dev": {
            "path": str(chrome_path),
            "status": chrome_result.status,
            "count": len(chrome_result.posts),
        },
        "openai_blog": {
            "path": str(openai_path),
            "status": openai_result.status,
            "count": len(openai_result.posts),
        },
        "claude_blog": {
            "path": str(claude_path),
            "status": claude_result.status,
            "count": len(claude_result.posts),
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))

    return 1 if "failure" in {hubtoday_result.status, chrome_result.status, openai_result.status, claude_result.status} else 0


if __name__ == "__main__":
    sys.exit(main())
