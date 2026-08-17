#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import tempfile
from pathlib import Path

from leaklens_core import (
    analyze_text,
    builtin_rules,
    find_source_map_reference,
    scan_local_files,
    same_origin,
    mask_value,
)


def check(name, value):
    if not value:
        raise AssertionError(name)
    print("[PASS]", name)


check(
    "sourceMappingURL",
    find_source_map_reference(
        "console.log(1);\n//# sourceMappingURL=app.js.map"
    ) == "app.js.map",
)

check(
    "same-origin",
    same_origin("https://a.example/x", "https://a.example/y")
    and not same_origin("https://a.example/x", "https://b.example/y"),
)

findings = analyze_text(
    'const api="/api/user/list"; '
    'const token="eyJabcdefghijk.abcdefghijk.abcdefgh";',
    "test.js",
    builtin_rules(),
)
check("endpoint finding", any(x.category == "endpoint" for x in findings))
check("secret finding", any(x.category == "secret" for x in findings))
check("masking", "*" in mask_value("1234567890123456"))

with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "app.js.map"
    p.write_text(
        json.dumps({
            "version": 3,
            "sources": ["src/api.js"],
            "sourcesContent": [
                'const u="/api/v1/profile"; const x="test@example.com";'
            ],
        }),
        encoding="utf-8",
    )
    bundle = scan_local_files([str(p)])
    check("source recovery", len(bundle.sources) == 1)
    check("local finding", len(bundle.findings) > 0)

print("\nAll LeakSentinel core self-tests passed.")
