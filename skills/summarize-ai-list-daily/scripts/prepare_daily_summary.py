#!/usr/bin/env python3
"""
Locate the previous-day ai-list folder and list markdown inputs for daily summary generation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

DEFAULT_ROOT = "/Users/yangyilin/docs/ai-list"
DEFAULT_TIMEZONE = "Asia/Shanghai"
HOURLY_PATTERN = re.compile(r"^\d{2}-\d{2}\.md$")
CURATED_FILES = {
    "hubtoday.md",
    "chrome-dev.md",
    "openai-blog.md",
    "claude-blog.md",
    "clawfeed.md",
    "horizon.md",
    "latent.md",
    "notion-yesterday.md",
    "wechat.md",
    "xhs.md",
}


@dataclass
class SourceFile:
    name: str
    path: str
    kind: str
    size_bytes: int
    read_order: int


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Prepare the previous-day ai-list markdown manifest for daily summary generation."
    )
    parser.add_argument("--root", default=DEFAULT_ROOT, help="ai-list root directory.")
    parser.add_argument(
        "--timezone",
        default=DEFAULT_TIMEZONE,
        help="IANA timezone used to resolve the previous day.",
    )
    parser.add_argument(
        "--date",
        help="Target archive date in YYYY-MM-DD. Defaults to the previous day in the selected timezone.",
    )
    parser.add_argument(
        "--now",
        help="Override current time with an ISO8601 timestamp for reproducible tests.",
    )
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Output format for the manifest.",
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


def classify_file(path: Path) -> tuple[str, int]:
    if path.name == "_all_sources_merged.md":
        return ("index", 5)
    if path.name in CURATED_FILES:
        return ("curated", 10)
    if HOURLY_PATTERN.fullmatch(path.name):
        return ("hourly", 30)
    return ("named", 20)


def build_manifest(target_dir: Path, archive_date: date) -> dict[str, object]:
    if not target_dir.is_dir():
        raise FileNotFoundError(f"目标目录不存在: {target_dir}")

    markdown_files = sorted(
        path for path in target_dir.glob("*.md") if path.is_file() and path.name != "daily.md"
    )
    if not markdown_files:
        raise ValueError("目标目录下没有可用于总结的 markdown 文件")

    index_files: list[SourceFile] = []
    summary_inputs: list[SourceFile] = []

    for path in markdown_files:
        kind, read_order = classify_file(path)
        entry = SourceFile(
            name=path.name,
            path=str(path),
            kind=kind,
            size_bytes=path.stat().st_size,
            read_order=read_order,
        )
        if kind == "index":
            index_files.append(entry)
        else:
            summary_inputs.append(entry)

    summary_inputs.sort(key=lambda item: (item.read_order, item.name))

    return {
        "archive_date": archive_date.isoformat(),
        "target_dir": str(target_dir),
        "daily_path": str(target_dir / "daily.md"),
        "input_count": len(markdown_files),
        "index_files": [asdict(item) for item in index_files],
        "summary_inputs": [asdict(item) for item in summary_inputs],
    }


def render_markdown(manifest: dict[str, object]) -> str:
    lines = [
        f"# Daily Summary Manifest ({manifest['archive_date']})",
        "",
        f"目标目录：{manifest['target_dir']}",
        f"输出文件：{manifest['daily_path']}",
        f"输入文件数：{manifest['input_count']}",
        "",
    ]

    index_files = manifest["index_files"]
    if index_files:
        lines.append("## 索引文件")
        lines.append("")
        for item in index_files:
            lines.append(
                f"- {item['name']} [{item['kind']}] {item['size_bytes']} bytes"
            )
        lines.append("")

    lines.append("## 总结输入")
    lines.append("")
    for item in manifest["summary_inputs"]:
        lines.append(
            f"- {item['name']} [{item['kind']}] 读取顺序={item['read_order']} {item['size_bytes']} bytes"
        )

    return "\n".join(lines).strip() + "\n"


def main() -> int:
    args = parse_args()
    tz = ZoneInfo(args.timezone)
    archive_date = resolve_archive_date(args.date, args.now, tz)
    target_dir = Path(args.root) / archive_date.isoformat()

    manifest = build_manifest(target_dir, archive_date)
    if args.format == "markdown":
        sys.stdout.write(render_markdown(manifest))
    else:
        sys.stdout.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
