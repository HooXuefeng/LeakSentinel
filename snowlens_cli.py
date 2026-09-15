#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from snowlens_core import (
    PRODUCT_NAME,
    PRODUCT_VERSION,
    SnowLensScanner,
    export_csv,
    export_html,
    export_json,
    export_snowedge,
    scan_local_files,
    snowedge_package,
)


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(
        prog="snowlens",
        description="Front-end source map and exposure analysis for authorized testing.",
    )
    value.add_argument("--version", action="version", version=f"{PRODUCT_NAME} {PRODUCT_VERSION}")
    source = value.add_mutually_exclusive_group(required=True)
    source.add_argument("--target", help="HTTP or HTTPS target URL")
    source.add_argument("--files", nargs="+", help="Local JS, map, JSON or text files")
    value.add_argument("--output", default="snowlens-output", help="Output directory")
    value.add_argument("--format", choices=("all", "json", "csv", "html", "snowedge"), default="all")
    value.add_argument("--stdout", action="store_true", help="Write SnowEdge interchange JSON to stdout")
    value.add_argument("--allow-cross-origin", action="store_true")
    value.add_argument("--derive-map-name", action="store_true")
    value.add_argument("--fetch-map-sources", action="store_true")
    value.add_argument("--timeout", type=int, default=15)
    value.add_argument("--max-scripts", type=int, default=50)
    value.add_argument("--no-verify-tls", action="store_true")
    value.add_argument("--proxy", default="")
    return value


def run(argv=None) -> int:
    args = parser().parse_args(argv)
    if args.target:
        scanner = SnowLensScanner(
            args.target,
            same_origin_only=not args.allow_cross_origin,
            derive_map_name=args.derive_map_name,
            fetch_map_sources=args.fetch_map_sources,
            timeout=max(2, min(args.timeout, 120)),
            max_scripts=max(1, min(args.max_scripts, 500)),
            verify_tls=not args.no_verify_tls,
            proxy=args.proxy or None,
        )
        bundle = scanner.scan(lambda _stage, message: print(message, file=sys.stderr))
    else:
        bundle = scan_local_files(args.files)

    if args.stdout:
        json.dump(snowedge_package(bundle), sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0

    output = Path(args.output).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    base = output / "snowlens-results"
    if args.format in {"all", "json"}:
        export_json(bundle, str(base) + ".json")
    if args.format in {"all", "csv"}:
        export_csv(bundle, str(base) + ".csv")
    if args.format in {"all", "html"}:
        export_html(bundle, str(base) + ".html")
    if args.format in {"all", "snowedge"}:
        export_snowedge(bundle, str(base) + ".snowedge.json")

    print(json.dumps({
        "product": PRODUCT_NAME,
        "version": PRODUCT_VERSION,
        "output": str(output),
        "resources": len(bundle.resources),
        "sources": len(bundle.sources),
        "findings": len(bundle.findings),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
