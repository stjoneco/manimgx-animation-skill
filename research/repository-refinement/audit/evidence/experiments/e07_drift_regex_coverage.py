"""A-8: how many documented `m.X` names does a drift test see?

Run with the manimgx tool's Python:  <python> e07_drift_regex_coverage.py <checkout>/skills/manimgx
"""
import re
import sys
from pathlib import Path

import manimgx as m

skill = Path(sys.argv[1])
files = [skill / "SKILL.md", *sorted(skill.glob("references/*.md"))]
narrow: set[str] = set()  # the regex used by test-antigravity's test_documented_manimgx_exports_exist
broad: set[str] = set()   # every m.X mention
for f in files:
    text = f.read_text(encoding="utf-8")
    narrow |= set(re.findall(r"`m\.([A-Za-z_][A-Za-z0-9_]*)`", text))
    broad |= set(re.findall(r"\bm\.([A-Za-z_][A-Za-z0-9_]*)", text))
exports = set(dir(m))
missing = sorted(n for n in broad if n not in exports and n not in {"X", "y", "Name"})
print(f"narrow regex: {len(narrow)} names | all mentions: {len(broad)} | missing exports: {missing}")
