import argparse
import json
import sys
from pathlib import Path

from .core import ROOT, build_packet, load, safe_path, validate_repository


def main():
    parser = argparse.ArgumentParser(description="Reference-first comic production")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="Check schemas, canon locks, geometry and available asset hashes")
    validate.add_argument("--require-assets", action="store_true")
    for command in ("packet", "render"):
        p = sub.add_parser(command)
        p.add_argument("page", help="Repository-relative page JSON")
        p.add_argument("--output", required=True, help="Repository-relative output path")
        p.add_argument("--allow-draft", action="store_true", help="Explicitly allow an unapproved review sample")
    args = parser.parse_args()
    try:
        if args.command == "validate":
            files = validate_repository(require_assets=args.require_assets)
            print(f"Validated {len(files)} manifests. Visual likeness still requires human review.")
        else:
            page = load(safe_path(ROOT, args.page))
            output = safe_path(ROOT, args.output)
            if args.command == "packet":
                data = build_packet(page, allow_draft=args.allow_draft)
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                print(f"Reference packet: {output.relative_to(ROOT)}")
            else:
                from .render import render_page
                render_page(page, output, allow_draft=args.allow_draft)
                print(f"Rendered PNG, JPEG and PDF: {output.with_suffix('.*').relative_to(ROOT)}")
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
