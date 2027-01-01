#!/usr/bin/env python3
"""Read-only SEO integrity validator for Carithm (golden_desert).

Checks:
- sitemap_index.xml references only existing child sitemaps
- Zero duplicate URLs across child sitemaps
- Every sitemap URL resolves to a local HTML file
- Canonical matches clean URL and no unintended noindex in sitemaps
- Zero broken internal links across all HTML files
- Zero redirecting (.html / trailing slash) internal links
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://carithm.vercel.app"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

CAN_PAT = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', re.I)
ROB_PAT = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', re.I)
HREF_PAT = re.compile(r'<a[^>]+href=["\']([^"\']+)["\']', re.I)


def find_file(path_str: str) -> Path | None:
    path = path_str.split("#")[0].split("?")[0].lstrip("/")
    if path in ("", "/"):
        return ROOT / "index.html" if (ROOT / "index.html").is_file() else None
    if path in ("audio", "audio/", "audio/app"):
        p = ROOT / "audio/src/cardiag/web/static/app.html"
        return p if p.is_file() else None
    if path == "audio/landing":
        p = ROOT / "audio/src/cardiag/web/static/landing.html"
        return p if p.is_file() else None
    for c in (ROOT / path, ROOT / path / "index.html", ROOT / f"{path.rstrip('/')}.html"):
        if c.is_file():
            return c
    return None


def main() -> int:
    errors: list[str] = []

    idx_path = ROOT / "sitemap_index.xml"
    if not idx_path.is_file():
        print("FAIL: sitemap_index.xml missing")
        return 1

    idx_tree = ET.parse(idx_path)
    child_locs = [e.text.strip() for e in idx_tree.findall(".//s:loc", NS) if e.text]
    seen_urls: dict[str, str] = {}

    for cloc in child_locs:
        cname = urlparse(cloc).path.lstrip("/")
        cp = ROOT / cname
        if not cp.is_file():
            errors.append(f"Missing child sitemap: {cname}")
            continue
        ctree = ET.parse(cp)
        for e in ctree.findall(".//s:loc", NS):
            u = e.text.strip()
            if u in seen_urls:
                errors.append(f"Duplicate sitemap URL {u} in {seen_urls[u]} and {cname}")
            seen_urls[u] = cname
            parsed = urlparse(u)
            if parsed.path != "/" and (parsed.path.endswith("/") or parsed.path.endswith(".html")):
                errors.append(f"Non-clean sitemap URL in {cname}: {u}")
            f = find_file(parsed.path)
            if f is None:
                errors.append(f"Sitemap URL missing local file ({cname}): {u}")
                continue
            txt = f.read_text(errors="ignore")
            cm = CAN_PAT.search(txt)
            can = cm.group(1) if cm else None
            if can != u:
                errors.append(f"Canonical mismatch for {u}: declared={can}")
            rm = ROB_PAT.search(txt)
            if rm and "noindex" in rm.group(1).lower():
                errors.append(f"Noindex page listed in sitemap ({cname}): {u}")

    html_files = sorted(f for f in ROOT.rglob("*.html") if ".git" not in f.parts)
    for f in html_files:
        rel = str(f.relative_to(ROOT))
        txt = f.read_text(errors="ignore")
        for raw in HREF_PAT.findall(txt):
            raw = raw.strip()
            if raw.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            if raw.startswith("http"):
                parsed = urlparse(raw)
                if parsed.netloc not in ("carithm.vercel.app", "www.carithm.vercel.app"):
                    continue
                path = parsed.path
            elif raw.startswith("/"):
                path = raw
            else:
                continue
            clean = path.split("#")[0].split("?")[0]
            if find_file(clean) is None:
                errors.append(f"Broken internal link: {rel} -> {raw}")
            elif clean.endswith(".html") or (clean != "/" and clean.endswith("/")):
                errors.append(f"Redirecting internal link: {rel} -> {raw}")

    print(f"Checked {len(child_locs)} child sitemaps, {len(seen_urls)} unique sitemap URLs, {len(html_files)} HTML files.")
    if errors:
        print(f"FAIL: {len(errors)} issue(s):")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("PASS: All sitemap, canonical, and internal-link checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
