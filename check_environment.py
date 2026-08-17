#!/usr/bin/env python3
import sys

print("LeakSentinel Environment Check")
print("=" * 36)
print("Python:", sys.executable)
print("Version:", sys.version.replace("\n", " "))

ok = True

try:
    import PySide6
    print("[PASS] PySide6:", PySide6.__version__)
except Exception as e:
    ok = False
    print("[FAIL] PySide6:", repr(e))

try:
    import requests
    print("[PASS] requests:", requests.__version__)
except Exception as e:
    ok = False
    print("[FAIL] requests:", repr(e))

if not ok:
    print()
    print("Install:")
    print(f'"{sys.executable}" -m pip install -r requirements.txt')
    raise SystemExit(1)

print("[PASS] Environment ready")
