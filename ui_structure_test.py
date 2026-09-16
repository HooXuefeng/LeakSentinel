#!/usr/bin/env python3
from pathlib import Path
import ast

src = Path(__file__).with_name("snowlens_qt.py").read_text(encoding="utf-8")
tree = ast.parse(src)

app = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "App")
methods = {n.name for n in app.body if isinstance(n, ast.FunctionDef)}

checks = [
    "show_page",
    "build_overview",
    "build_scan_page",
    "build_resources_page",
    "build_findings_page",
    "build_sources_page",
    "build_rules_page",
    "build_project_page",
    "refresh_overview",
]

for name in checks:
    if name not in methods:
        raise SystemExit("[FAIL] " + name)
    print("[PASS]", name)

assert "overview_findings" in src
assert "overview_inspector" in src
assert "resource_detail" in src
assert "finding_detail" in src
assert "PipelineWidget" in src
print("[PASS] master-detail UI structure")
assert 'self.sidebar.setFixedWidth(220)' in src
assert '["90%", "100%", "110%", "120%", "130%"]' in src
assert 'QSettings("SnowPeak", "SnowLens")' in src
assert '"code": "#F3F6FB"' in src
print("[PASS] shared Snow visual scale and palette")
