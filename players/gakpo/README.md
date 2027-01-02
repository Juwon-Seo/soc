# Cody Gakpo (코디 학포, Cody Mathès Gakpo, b. 1999-05-07, forward) - raw data (collection only, no judgement)

**Transfermarkt player id: 434675** (Wikidata Q28801927, P2446 = 434675; Q-id from en.wikipedia `Cody_Gakpo` action=info; `wikidata.json.gz`). Confirmed: tmapi performance-game returns PSV Eindhoven 383, Liverpool 31 (+ PSV U21/Jong PSV 9715, U19 4575, U17 39212, UEFA U19 50627; Netherlands national teams excluded). final_scores spec suggestion: `gakpo:<prefix>:434675`.

Collected 2026-12-03 (15:10-16:50 UTC). **Data cutoff 2026-12-03. ACTIVE at Liverpool FC.** **Last played club game: 2026-11-08 Crystal Palace 1-3 Liverpool (PL, away, TM 4899347), started, 76 min, 0 G 0 A.** Then 2 Netherlands games (11-13, 11-16), then TM 'injured' for Liverpool 2026-11-22, 11-25, 11-29, 12-02.
Nothing outside players/gakpo/raw/ (and own scratch dir) written; nothing committed. FotMob not called (API closed). fbref/worldfootball/zerozero/ogol/11v11/sofascore not fetched (some appear only as WebSearch result titles).

## Sources
- **TM**: `tmapi-alpha.transfermarkt.technology/player/434675/performance-game` (Accept: application/json; 731 entries, gz); `clubs`/`players` name lookups; `game/<id>` JSON (Accept: */*) for **all 351 senior played games + 2 unplayed other legs** (353 files: 208 copied read-only from other players' raw folders / `_bulk.tar.gz` members (`tm_api_games_copied_from.csv`), 145 fetched; one TM connection, >= 3.1 s; no 403/429 on the API). All goal/assist events come from game JSON (actionId 204 pen / 206 OG; actionReasonId -> assist type). **No TM HTML match reports** (JSON only). TM HTML: honours page (`tm_honours.html.gz`; first try 405 Human Verification, later 200) and 6 league tables (NL1 2021-22, 2022-23; NL2 2018-19..2021-22). Further TM table pages (NL3, NO1, ZYP1, SL1, C1, ISR1) answered 405 repeatedly -> stopped, used en.wikipedia instead.
- **Dates**: date_local = TM UTC converted to Europe/Amsterdam (PSV) / Europe/London (Liverpool); no game changes date.
- **ESPN** (`site.api.espn.com/apis/site/v2/sports/soccer/<league>/scoreboard?dates=` date 0/+1/-1 -> `summary?event=`; >= 1.05 s): searched for every played senior game; **found 351 of 351** (6 summaries reused from other collectors' espn folders). Leagues: ned.1 106, ned.cup 9, ned.supercup 3, eng.1 135, eng.fa 11, eng.league_cup 14, eng.charity 1, uefa.champions 26, uefa.champions_qual 10, uefa.europa 29, uefa.europa_qual 2, uefa.europa.conf 5. **ESPN has no assisters and no commentary for Eredivisie 2018-19 and 2019-20** (keyEvents only scorer); later seasons have keyEvent assisters + Opta commentary.
- **Wikipedia**: en + nl `Cody Gakpo` (en updated to match played 2026-11-08; nl has assists and a separate Jong PSV table): `wiki/en_wikitext.txt`, `wiki/nl_wikitext.txt`. League tables `tables/`.
- **Web**: 12 WebSearch checks (web_checks.csv; search-result summaries of NOS, Omroep Brabant, Eredivisie.nl, VI, Sky Sports, Fox Sports, Voetbalkrant etc.; pages not fetched).

## Files
| File | Content | Rows |
|---|---|---|
| tm_performance_game.json.gz, tm_games_all.csv | performance-game, every entry (incl. national, youth, unplayed) | 731 |
| tm_games.csv | every played senior club game (PSV 383, Liverpool 31): gameId, date_utc, date_local, tz_used, season, competitionId, competition, round, club, venue, opponent, score_club_opp, score_home_away (both incl. shoot-out goals), gameState, addition, isStarting, playedMinutes, goals, assists, penGoals, ownGoals, cards | 351 |
| tm_games_youth_reserve.csv, tm_games_youth_reserve_counts.csv | Jong PSV (Eerste Divisie) 25 games 17 G 4 A; PSV U19/U17/UEFA Youth League 38 games (excluded later; counts by season/competition) | 63 / 10 |
| tm_api_games/<gameId>.json, tm_api_games_copied_from.csv | TM game JSON | 353 |
| tm_events.csv | every goal in those JSONs (minute 45+2 style, score after home-away, side, scorer, assister, goal_desc, assist_type, penalty, own_goal, gak_scorer / gak_assist_other / gak_passive_for_opponent flags, raw ids) | 1182 |
| tm_match_info.csv, tm_subs_gak.csv, tm_two_leg_ties.csv, tm_minutes_check.csv | match meta incl. other legs / his substitutions / two-leg ties (38 legs = 19 ties, all other legs present; CLQ/ELQ ties paired manually because TM JSON has no leg link) / API minutes vs JSON lineup+subs (349 consistent, D8) | 353 / 245 / 38 / 351 |
| espn/<eventId>.json.gz, espn/index.json, espn_tm_map.csv | ESPN summaries, TM<->ESPN map | 351 |
| espn_events.csv | every ESPN scoring keyEvent (date, competition, opponent, minute, team, scorer, assister, type, eventId, tm_gameId, text) | 1182 |
| espn_gak_check.csv, espn_gak_roster.csv, espn_commentary_gak.csv | per TM goal/assist ESPN keyEvent status / his ESPN roster rows (starter = TM in all 351) / commentary goal lines near each event | 187 / 351 / 183 |
| **gak_goal_assist_events.csv** | every TM goal (108) and assist (79) with ESPN keyEvent + commentary status, + 1 ESPN-only assist | 188 |
| **gak_assists_all.csv** | every TM assist (79) + 1 ESPN-only: TM type, ESPN, web, `sources_naming_gakpo`, flag `ONE SOURCE (TM only)` / `TM + web only` / `NOT IN TM` | 80 |
| web_checks.csv | web second-source checks | 12 |
| wiki/, wiki_career.csv, tm_vs_wiki.csv | en/nl rows per club-season; TM vs en vs nl per club-season (incl. Jong PSV) | 37 / 14 |
| ranks_elo_check.txt | opponents of every G/A game + every non-league game vs elo/opponent_elo_by_team_season.csv (+aliases): HIT 144, MISS 17 | 161 |
| ranks.txt, tables/ | `league|season|rank|teams|team|source` for the 17 MISS opponent-seasons; tables/ = TM tables (6, gz) + parsed `tm_tables_parsed.txt` + en.wiki raw (gz) | 17 |
| tm_honours.html.gz, honours.csv, honours_wiki_en.txt | TM honours (+ en.wiki Honours section) | 35 |
| career.txt, discrepancies.txt | stints, tiers, first/last games, finals; D1-D10 | |
| tm_club_names.csv, tm_player_names.csv, wikidata.json.gz, scripts/ | scripts adapted from players/richarlison collector (g2, copyapi, fetchapi, tmbuild, split, espn, espnparse, assists, assistsall, minchk, wikicar, cmpwiki2, eloc, st, tables, honours) | |

## Totals by club (senior official games): games / goals / assists
| Club | TM (API = JSON events) | en.wiki apps/goals | nl.wiki apps/goals/assists | ESPN |
|---|---|---|---|---|
| PSV 2017-22 (to 2022-11-12) | 159 / 55 / 50 (10,349 min; 3 pen) | 159 / 55 | 159 / 55 / 50 | 159 games; 55/55 goals; assists: 39 of 50 named (+1 ESPN-only); 11 not named (9 = 2018-20 seasons without ESPN assisters) |
| Liverpool 2023-26 | 192 / 53 / 29 (12,066 min; 2 pen) | 192 / 53 | 192 / 53 / 29 | 192; 53/53; 26 of 29 (3 not named = PK won) |
| **Total** | **351 / 108 / 79** (22,415 min; 5 pen goals; 0 own goals) | 351 / 108 | 351 / 108 / 79 | 351 / 108 of 108 / 65 of 79 (+1 ESPN-only) |
| Jong PSV (reserve, excluded) | 25 / 17 / 4 | 26 / 17 | 26 / 17 / 6 | - |
Every club-season equal TM = en = nl (games, goals) and TM = nl (assists) for senior teams; only Jong PSV 2017-18 differs (D1).
Per competition (TM g/G/A): PSV NL1 106/36/39, NLP 9/3/2, NLSC 3/1/3, CL 1/0/0, CLQ 12/2/1, ELQ 6/4/0, EL 17/6/4, UCOL 5/3/1; Liverpool GB1 135/33/21, FAC 11/0/0, CGB 14/11/2, CL 23/5/4, EL 8/4/2, GBCS 1/0/0.

## Assists (79 TM)
- TM types: Pass 39, Cross 21, Corner 12, Penalty: Fouled player 4, Free kick 1, Header 1, blank 1 (ESPN confirms). No 'Shot on goal' / deflection / OG-induced.
- ESPN keyEvent (+ commentary where present) names Gakpo on 65.
- **TM + web only (9)** (Eredivisie 2018-19/2019-20, ESPN has no assisters): 2019-02-03 Fortuna, 02-24 Feyenoord, 03-09 NAC, 04-21 ADO, 08-18 Heracles, 09-22 Ajax, 10-06 VVV, 11-10 Willem II, 2020-02-08 Willem II.
- **ONE SOURCE (TM only) (5)**: 4 PK won (2019-09-14 Vitesse, 2023-04-30 Tottenham, 2023-11-30 LASK, 2025-02-01 Bournemouth) and 2019-04-04 PEC Zwolle 90+4' (web conflict: Omroep Brabant Gakpo / FCUpdate Ihattaren).
- **Not in TM, ESPN names him (1)**: 2021-01-16 Sparta 24' Mauro Júnior (TM: Madueke).
- Goals TM credits to him that ESPN gives to someone else / as OG, or vice versa: **none** (108/108).

## Gaps
- No TM HTML reports (JSON only); no FotMob. ESPN Eredivisie 2018-20 without assisters/commentary (web only, search summaries).
- Several TM table pages blocked (405) -> en.wiki used; Cypriot 2019-20 table from wiki template (season abandoned).
- Raw folder ~21 MB.
