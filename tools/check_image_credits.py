#!/usr/bin/env python3
"""Gate: fail if an image lacks credit/dimensions/type, or a species page is a 503 error page."""
import json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
index = (root / "index.html").read_text(encoding="utf-8")
m = re.search(r"var DATA=(\[.*?\]);\n", index, re.S)
if not m:
    raise SystemExit("DATA not found in index.html")
data = json.loads(m.group(1))
errors = []
for row in data:
    if row.get("hinh_anh"):
        slug = row.get("url_trang_loai", "").rsplit("/", 1)[-1].removesuffix(".html")
        if not str(row.get("hinh_chu_thich") or "").strip():
            errors.append(f"{slug}: missing hinh_chu_thich")
        if not (row.get("hinh_w") and row.get("hinh_h")):
            errors.append(f"{slug}: missing hinh_w/hinh_h")
        if row.get("loai_anh") not in {"tieu-ban-tam", "anh-khac", "ban-ve-typus"}:
            errors.append(f"{slug}: invalid loai_anh {row.get('loai_anh')!r}")
for page in (root / "loai").glob("*.html"):
    if "Backend.max_conn" in page.read_text(encoding="utf-8", errors="replace"):
        errors.append(f"{page.name}: contains 503 error page")
if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print(f"OK: {len(data)} records, image credit/dimension/type gate passed")
