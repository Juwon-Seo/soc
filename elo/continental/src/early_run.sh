#!/bin/bash
# Build elo/continental/concacaf_early.csv (CONCACAF Champions' Cup 1962-1984) and afc_early.csv
# (Asian Champion Club Tournament 1967-1971), cross-border games only.  Existing concacaf.csv / afc.csv
# (1985/86 onwards) are not touched.
# Raw pages live outside git:  W=<scratch>/cont2/ccf_afc
#  1) RSSSF (>=2 s between requests): tablesc/cacups{62,63,67..84}.html, tablesc/ca1.html (1964/65 results),
#     tablesa/ascup{67,68,70,71,72}.html  -> $W/rsssf/   (ascup68 = 1969 tournament, ascup72 = cancelled)
#     Wikipedia raw (action=raw): <Y>_CONCACAF_Champions'_Cup -> $W/wiki/ccc<Y>.txt,
#     <Y>_Asian_Champion_Club_Tournament -> $W/wiki/acc<Y>.txt
#  2) text, parse, check (below).  Manual decisions: ccf_early_manual.json (venues, round-robin team
#     countries, dropped legs); AFC rules are in afc_early_parse.py.
set -e
W=${1:?scratch dir}
D=$(cd "$(dirname "$0")" && pwd)
python3 -I "$D/ccf_totext.py" "$W/rsssf" "$W/txt"
for y in 1967 1969 1970 1971; do python3 -I "$D/ccf_wiki_boxes.py" ACC $y "$W/wiki/acc$y.txt"; done > "$W/wiki_acc.jsonl"
for y in 1962 1963 1964 1965 $(seq 1967 1984); do python3 -I "$D/ccf_wiki_boxes.py" CCC $y "$W/wiki/ccc$y.txt"; done > "$W/wiki_ccc.jsonl"
python3 -I "$D/ccf_early_parse.py" "$W/txt" "$D/../concacaf_early.csv" --debug "$W/ccc_dbg.txt"
python3 -I "$D/afc_early_parse.py" "$W/txt" "$D/../afc_early.csv" --wiki "$W/wiki_acc.jsonl"
python3 -I "$D/early_check_wiki.py" "$D/../concacaf_early.csv" "$W/wiki_ccc.jsonl" > "$W/check_ccc.txt"
python3 -I "$D/early_check_wiki.py" "$D/../afc_early.csv" "$W/wiki_acc.jsonl" > "$W/check_acc.txt"
