#!/bin/bash
# Rebuild elo/continental/concacaf.csv (CONCACAF club cups 1985-2019, cross-border games only).
# Raw pages live outside git:  W=<scratch>/cont_ccf  (rsssf/*.html, wiki/*.txt)
#  1) RSSSF: tablesc/cacups{85..99,00..09,2010..2019}.html  -> $W/rsssf/
#     Wikipedia raw: <Year>_North_American_SuperLiga, 2019_Leagues_Cup, 2018/2019_Campeones_Cup -> $W/wiki/
#  2) python3 -I ccf_totext.py $W/rsssf $W/txt
#  3) python3 -I ccf_parse_rsssf.py $W/txt $W/parsed.json --debug      (uses ccf_pages.json: sections, skipped
#     qualifying ranges (UNCAF/CFU from 1998), CCL start lines, zone resets)
#  4) python3 -I ccf_wiki_boxes.py SPL 2007 $W/wiki/superliga2007.txt ... > $W/wikiboxes.jsonl
#  5) python3 -I ccf_build.py $W/parsed.json ../concacaf.csv --wiki $W/wikiboxes.jsonl --report
#     (ccf_teams.json: club countries for round-robin lines; ccf_places.json: venue -> country;
#      ccf_overrides.json: manual fixes; ccf_extra.json: lines RSSSF printed without column spacing)
#  6) check: python3 -I ccf_compare_wiki.py ../concacaf.csv.debug.json $W/wikiccl.jsonl  (Wikipedia football boxes)
set -e
W=${1:?scratch dir}
D=$(cd "$(dirname "$0")" && pwd)
python3 -I "$D/ccf_totext.py" "$W/rsssf" "$W/txt"
python3 -I "$D/ccf_parse_rsssf.py" "$W/txt" "$W/parsed.json"
python3 -I "$D/ccf_build.py" "$W/parsed.json" "$D/../concacaf.csv" --wiki "$W/wikiboxes.jsonl" --report | grep -v '^RRTEAM' || true
rm -f "$D/../concacaf.csv.debug.json"
