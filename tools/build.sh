#!/bin/bash
# Full site build (24 Dec 2026). Every step is idempotent. Then: git add -A, commit, push, check live.
set -e
cd "$(dirname "$0")/.."
python3 tools/split_pages.py unsplit
python3 tools/site_update.py
python3 tools/theme_pages.py
python3 tools/tp_links.py
python3 tools/panel_fixes.py
python3 tools/travel_build.py
python3 tools/design_pages.py
python3 tools/split_pages.py split
