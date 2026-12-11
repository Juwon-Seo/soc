#!/bin/bash
# Rebuild elo/continental/caf.csv (CAF club cups: Champions Cup/League 1964-2016, Cup Winners' Cup 1975-2003,
# CAF Cup 1992-2003, Confederation Cup 2004-2016, Super Cup 1993-2016 by year played; cross-border games only).
# Raw pages live outside git:  W=<scratch>/cont2/caf  (rsssf/tablesa/afcupYY.html + afsup.html, wiki/*.txt)
#  1) RSSSF: https://rsssf.org/tablesa/afcup{64,66..99,00..09,2010..2016}.html and afsup.html -> $W/rsssf/tablesa/
#     (>=2 s between requests; stop on 403/429)
#  2) Wikipedia raw: python3 -I caf_fetch_wiki.py $W/wiki
#  3) python3 -I caf_totext.py $W/rsssf/tablesa $W/txt
#  4) python3 -I caf_parse_rsssf.py $W/txt $W/parsed.json --debug   (unparsed score lines are listed)
#  5) python3 -I caf_build.py ... (first pass, writes the .debug.json with all games incl. same-country)
#  6) python3 -I caf_wiki_extract.py $W/wiki $W/wiki.json
#     python3 -I caf_check_wiki.py ../caf.csv.debug.json $W/wiki.json $W/wmatch.json --list > $W/check.log
#  7) python3 -I caf_build.py ... --wiki $W/wmatch.json  (src rsssf+wikipedia, a.e.t. from Wikipedia)
# Manual inputs: caf_manual.json (abandoned / awarded / replayed legs, venue fixes), caf_countries.json
# (Lib code, RSSSF nation-column errors, group-stage club names), caf_places.json (venue -> country).
set -e
W=${1:?scratch dir}
D=$(cd "$(dirname "$0")" && pwd)
python3 -I "$D/caf_totext.py" "$W/rsssf/tablesa" "$W/txt"
python3 -I "$D/caf_parse_rsssf.py" "$W/txt" "$W/parsed.json"
python3 -I "$D/caf_build.py" "$W/parsed.json" "$W/txt/afsup.txt" "$D/../caf.csv" --report > "$W/build1.log"
python3 -I "$D/caf_wiki_extract.py" "$W/wiki" "$W/wiki.json"
python3 -I "$D/caf_check_wiki.py" "$D/../caf.csv.debug.json" "$W/wiki.json" "$W/wmatch.json" --list > "$W/check.log"
python3 -I "$D/caf_build.py" "$W/parsed.json" "$W/txt/afsup.txt" "$D/../caf.csv" --wiki "$W/wmatch.json" --report > "$W/build.log"
mv "$D/../caf.csv.debug.json" "$W/caf.csv.debug.json"
grep -v '^COUNT' "$W/build.log" || true
