"""Print a pruned directory tree with depth, size, and ignore limits."""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_IGNORES = (".git", "node_modules", "__pycache__")


def parse_size(text):
    """Turn a size such as 12, 512k, or 2M into bytes."""
    match = re.fullmatch(r"(\d+)([kKmM]?)", text.strip())
    if not match:
        raise argparse.ArgumentTypeError(f"invalid size: {text!r}")
    value = int(match.group(1))
    unit = match.group(2).lower()
    if unit == "k":
        return value * 1024
    if unit == "m":
        return value * 1024 * 1024
    return value


def is_ignored(path, ignores):
    return any(path.name == pattern for pattern in ignores)


def scan(root, depth, max_size, ignores, min_size=0):
    """Collect tree rows below root, stopping at depth and size limits."""
    root = Path(root)
    rows = []

    def visit(path, level):
        try:
            entries = sorted(path.iterdir(), key=lambda item: (item.is_file(), item.name))
        except PermissionError:
            rows.append({"path": path, "level": level, "size": 0, "kind": "denied"})
            return
        for entry in entries:
            if is_ignored(entry, ignores):
                continue
            try:
                is_file = entry.is_file()
                size = entry.stat().st_size if is_file else 0
            except OSError:
                is_file = False
                size = 0
            if is_file and (size < min_size or size > max_size):
                continue
            kind = "file" if is_file else "dir"
            rows.append({"path": entry, "level": level, "size": size, "kind": kind})
            if not is_file and level + 1 < depth:
                visit(entry, level + 1)

    visit(root, 0)
    return rows


def human_size(size):
    """Format a byte count with a short unit suffix."""
    for unit in ("B", "K", "M", "G"):
        if size < 1024 or unit == "G":
            if unit == "B":
                return f"{size:.0f}B"
            return f"{size:.1f}{unit}"
        size /= 1024


def render(rows, root_name, show_size=True):
    """Turn scan rows into a plain text tree."""
    lines = [root_name]
    for row in rows:
        indent = "  " * row["level"]
        label = row["path"].name
        if row["kind"] == "dir":
            label += "/"
        elif row["kind"] == "denied":
            label += " (unreadable)"
        elif show_size:
            label += f"  {human_size(row['size'])}"
        lines.append(f"{indent}|-- {label}")
    return "\n".join(lines)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="dirtree",
        description="Print a directory tree with depth, size, and ignore limits.",
    )
    parser.add_argument("root", nargs="?", default=".", help="directory to walk")
    parser.add_argument("--depth", type=int, default=3, help="levels below the root")
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="NAME",
        help="extra name to skip; repeatable",
    )
    parser.add_argument("--max-size", type=parse_size, default=parse_size("10M"))
    parser.add_argument("--min-size", type=parse_size, default=0)
    parser.add_argument("--no-size", action="store_true", help="hide the size column")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.depth < 1:
        print("dirtree: depth must be at least 1", file=sys.stderr)
        return 2
    ignores = DEFAULT_IGNORES + tuple(args.ignore)
    try:
        rows = scan(args.root, args.depth, args.max_size, ignores, args.min_size)
    except FileNotFoundError:
        print(f"dirtree: no such directory: {args.root}", file=sys.stderr)
        return 2
    root_name = Path(args.root).resolve().name
    print(render(rows, root_name, show_size=not args.no_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
