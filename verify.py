#!/usr/bin/env python3
"""Pre-flight gate for DynamicIsland.cpp — automates the manual checks from
DYNAMIC-ISLAND-CONTEXT.md §2: CRLF scan, settings-YAML parse, and the Windhawk
clang -fsyntax-only pass. Run from the repo root:  python verify.py
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).with_name("DynamicIsland.cpp")
CLANG = r"C:\Program Files\Windhawk\Compiler\bin\clang++.exe"
CLANG_INCLUDE = r"C:\Program Files\Windhawk\Compiler\include"

fails = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}{(' — ' + detail) if detail else ''}")
    if not ok:
        fails.append(name)


# 1. Line endings: the doc requires LF only (CRLF count must stay 0).
raw = SRC.read_bytes()
crlf = raw.count(b"\r\n")
check("CRLF count == 0", crlf == 0, f"{crlf} found")
try:
    text = raw.decode("utf-8")
    check("UTF-8 clean", True)
except UnicodeDecodeError as e:
    check("UTF-8 clean", False, str(e))
    text = ""

# 2. Settings YAML: slice the ==WindhawkModSettings== block, keep the /* */ body.
m = re.search(r"// ==WindhawkModSettings==\s*/\*(.*?)\*/\s*// ==/WindhawkModSettings==",
              raw.decode("utf-8"), re.S)
if not m:
    check("settings YAML block found", False)
else:
    try:
        import yaml
        doc = yaml.safe_load(m.group(1))
        n = len(doc) if isinstance(doc, (list, dict)) else 0
        check("settings YAML parses", isinstance(doc, (list, dict)) and n > 0,
              f"{n} top-level entries")
    except ImportError:
        print("[SKIP] settings YAML parse — PyYAML not installed")
    except Exception as e:
        check("settings YAML parses", False, str(e))

# 3. Compile gate: Windhawk clang -fsyntax-only, 0 errors / 0 warnings.
with tempfile.TemporaryDirectory() as tmp:
    mod = Path(tmp) / "mod.wh.cpp"
    mod.write_bytes(raw)
    cmd = [CLANG, "-x", "c++", "-std=c++23", "-target", "x86_64-w64-mingw32",
           "-DUNICODE", "-D_UNICODE", "-DWINVER=0x0A00", "-D_WIN32_WINNT=0x0A00",
           "-DWH_MOD", "-DWH_EDITING", "-include", "windhawk_api.h",
           "-I" + CLANG_INCLUDE, "-Wall", "-Wextra", "-Wno-unused-parameter",
           "-Wno-missing-field-initializers", "-fsyntax-only", str(mod)]
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    errs = [ln for ln in proc.stderr.splitlines() if "error:" in ln]
    warns = [ln for ln in proc.stderr.splitlines() if "warning:" in ln]
    check("clang -fsyntax-only: 0 errors", not errs, "; ".join(errs[:3]))
    check("clang -fsyntax-only: 0 warnings", not warns, "; ".join(warns[:3]))

print()
if fails:
    print(f"FAILED: {', '.join(fails)}")
    sys.exit(1)
print("All checks passed.")
