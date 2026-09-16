#!/usr/bin/env python3
from pathlib import Path
import ast

root = Path(__file__).parent
gui_path = root / "snowlens_qt.py"
core_path = root / "snowlens_core.py"

for path in [gui_path, core_path]:
    ast.parse(path.read_text(encoding="utf-8"))
    print("[PASS]", path.name, "parses")

src = gui_path.read_text(encoding="utf-8")
tree = ast.parse(src)

app = next(
    (n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "App"),
    None
)
if app is None:
    raise SystemExit("[FAIL] App missing")

methods = {
    n.name for n in app.body
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
}

required = {
    "build_ui", "show_page", "build_overview", "build_scan_page",
    "build_resources_page", "build_findings_page", "build_sources_page",
    "build_rules_page", "build_project_page", "refresh_overview",
    "refresh_resources", "refresh_findings", "refresh_sources",
    "refresh_rules", "start_scan",
}

missing = sorted(required - methods)
if missing:
    raise SystemExit("[FAIL] missing App methods: " + ", ".join(missing))

qt_inherited = {
    "setWindowTitle", "resize", "setWindowFlags", "setCentralWidget",
    "setStyleSheet", "isFullScreen", "showFullScreen", "showMaximized",
    "setAcceptDrops", "setWindowIcon",
}

calls = set()
for node in ast.walk(app):
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
    ):
        calls.add(node.func.attr)

unresolved = sorted(calls - methods - qt_inherited)
if unresolved:
    raise SystemExit("[FAIL] unresolved self calls: " + ", ".join(unresolved))

for name in [
    "TitleBar", "PipelineWidget", "_write_crash_log",
    'self.show_page("工作台")', "Qt.FramelessWindowHint",
]:
    if name not in src:
        raise SystemExit("[FAIL] missing UI/startup element: " + name)

print("[PASS] App method resolution")
print("[PASS] v1 list + inspector architecture")
print("[PASS] custom title bar")
print("[PASS] crash guard")

spec = (root / "SnowLens.spec").read_text(encoding="utf-8")
for runtime_name in ("icuuc.dll", "icudt78.dll", "ucrtbase.dll", "api-ms-win-"):
    if runtime_name not in spec:
        raise SystemExit("[FAIL] packaged runtime exclusion missing: " + runtime_name)
print("[PASS] Qt runtime conflict exclusions")
