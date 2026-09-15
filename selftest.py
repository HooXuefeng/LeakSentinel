#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import tempfile
from pathlib import Path

from snowlens_core import (
    analyze_text,
    builtin_rules,
    export_snowedge,
    find_source_map_reference,
    load_project,
    save_project,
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

    project = Path(td) / "review.snowlens"
    save_project(str(project), {"target": "local-files"}, [], bundle)
    config, custom_rules, restored = load_project(str(project))
    check("project config recovery", config["target"] == "local-files")
    check("project result recovery", len(restored.findings) == len(bundle.findings))
    check("project source recovery", restored.sources[0].content == bundle.sources[0].content)

    handoff = Path(td) / "review.snowedge.json"
    export_snowedge(bundle, str(handoff))
    package = json.loads(handoff.read_text(encoding="utf-8"))
    check("SnowEdge schema", package["schema"] == "snowedge-import/1")
    check("SnowEdge producer", package["producer"]["name"] == "SnowLens")
    check("SnowEdge record count", package["record_count"] == len(bundle.findings))
    check("SnowEdge password-free", not any(row.get("password") for row in package["records"]))

print("\nAll SnowLens core self-tests passed.")
