#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create the dated output directory and print the target hourly markdown path."
    )
    parser.add_argument(
        "--root",
        default="/Users/yangyilin/docs/ai-list",
        help="Root directory for hourly markdown archives.",
    )
    parser.add_argument(
        "--timezone",
        default="Asia/Shanghai",
        help="IANA timezone name used to derive the output date and hour.",
    )
    parser.add_argument(
        "--now",
        help="Optional ISO-8601 datetime for testing. Defaults to current time in the selected timezone.",
    )
    return parser.parse_args()


def resolve_now(now_arg: str | None, timezone: str) -> datetime:
    tz = ZoneInfo(timezone)
    if not now_arg:
        return datetime.now(tz)

    parsed = datetime.fromisoformat(now_arg)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=tz)
    return parsed.astimezone(tz)


def main() -> int:
    args = parse_args()
    now = resolve_now(args.now, args.timezone)

    date_str = now.strftime("%Y-%m-%d")
    hour_label = now.strftime("%H-00")

    date_dir = Path(args.root) / date_str
    date_dir.mkdir(parents=True, exist_ok=True)

    file_path = date_dir / f"{hour_label}.md"

    payload = {
        "timezone": args.timezone,
        "now": now.isoformat(),
        "date": date_str,
        "hour_label": hour_label,
        "date_dir": str(date_dir),
        "file_path": str(file_path),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
