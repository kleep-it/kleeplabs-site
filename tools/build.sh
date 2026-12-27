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
python3 tools/rb_deeplink.py
python3 tools/ig_page.py
python3 tools/campaign_tag.py
# safety: every design page must be in the sitemap
n_d=$(ls d/*.html | wc -l); n_s=$(grep -o 'kleeplabs.com/d/[^<]*</loc>' sitemap.xml | wc -l)
[ "$n_d" = "$n_s" ] || { echo "SITEMAP MISMATCH: $n_d design pages, $n_s in sitemap"; exit 1; }
python3 tools/count_fix.py
python3 tools/lastmod.py
