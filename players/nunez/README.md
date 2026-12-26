# Darwin Núñez (다르윈 누녜스) - raw data (collection only, no judgement)

**Transfermarkt player id: 546543** (Wikidata Q46372260, P2446 = 546543; Q-id from en.wikipedia `Darwin Núñez` action=info; `raw/wikidata.json.gz`). Confirmed: tmapi performance-game returns Peñarol 861, Almería 3302, Benfica 294, Liverpool 31, Al-Hilal 1114, Al-Diriyah 52358 (+ Uruguay 3449 / Uruguay U20 22989, excluded). final_scores spec suggestion: `nunez:<prefix>:546543`.

Collected 2026-12-03 (15:10-16:40 UTC). **Data cutoff 2026-12-03. ACTIVE: on loan at Al-Diriyah (Saudi Pro League) from Al-Hilal since 2026-08-22.** **Last played game: 2026-11-26 SA1 Al-Faisaly 2-2 Al-Diriyah (away, TM 4976973), started, 90 min, 0 G 0 A.**
Nothing outside players/nunez/ (and own scratch dir) written; nothing committed. FotMob not called. fbref/worldfootball/zerozero/ogol/11v11/sofascore not fetched.

## Sources
- **TM**: `tmapi-alpha.transfermarkt.technology/player/546543/performance-game` (Accept: application/json; 574 entries), `clubs`/`players` name lookups, `game/<id>` JSON (Accept: */*) for **all 317 played club games + 1 unplayed other leg** (318 files: 244 copied read-only from other players' raw folders (`tm_api_games_copied_from.csv`), 74 fetched; one TM connection, >= 3.1 s; no 403/405/429). All goal/assist events from game JSON. **No TM HTML match reports.** TM HTML: honours page only (`tm_honours.html.gz`; one 405 then OK after 90 s).
- **Dates**: date_local = TM UTC converted to America/Montevideo (Peñarol), Europe/Madrid, Europe/Lisbon, Europe/London, Asia/Riyadh (Al-Hilal, Al-Diriyah; also used for ACLE away games).
- **ESPN** (scoreboard date 0/+1/-1 -> summary; >= 1.05 s): **309 of 317** games found (4 copied from other players). Leagues: uru.1, conmebol.sudamericana, conmebol.libertadores, esp.2 (also play-off), uefa.champions_qual, por.1, por.taca.portugal, uefa.europa, uefa.champions, eng.charity, eng.1, eng.league_cup, eng.fa, ksa.1, afc.champions, ksa.kings.cup. Missing: Taça de Portugal 2020-21 x4 (not on scoreboard), Taça da Liga x3 + Supertaça x1 (no ESPN league). **uru.1 (15 games) and Taça de Portugal 2021-22 (2): score only** (no keyEvents/roster). **esp.2 and ksa.1/ksa.kings.cup: keyEvents but never an assister**; England/Portugal/UEFA/CONMEBOL/AFC: keyEvent assister + Opta commentary.
- **Wikipedia**: en + es `Darwin Núñez` (both updated to match played 2026-10-30): `raw/wiki/en_wikitext.txt`, `raw/wiki/es_wikitext.txt` (es has assists). League tables: `raw/tables/` (en.wiki).
- **Web**: 15 WebSearch checks (`web_checks.csv`, summaries only; pages not fetched) for Uruguay / Taça goals and every assist without ESPN assister.

## Files (raw/)
| File | Content | Rows |
|---|---|---|
| tm_performance_game.json.gz, tm_games_all.csv | performance-game, every entry (incl. national, unplayed with participation state) | 574 |
| tm_games.csv | every played senior club game: gameId, date_utc, date_local, tz_used, season, competitionId (Uruguay stage: URUC Clausura / URUI Intermedio / URUP championship play-off), competition, round, club, venue, opponent, score_club_opp, score_home_away (incl. shoot-out goals), gameState, addition, isStarting, playedMinutes, goals, assists, penGoals, ownGoals, cards | 317 |
| tm_games_youth_reserve.csv, tm_games_youth_reserve_counts.csv | none: TM has no reserve/youth rows for him (header + note only) | 0 |
| tm_api_games/<gameId>.json, tm_api_games_copied_from.csv | TM game JSON | 318 |
| tm_events.csv | every goal in those JSONs (minute, score after home-away, side, scorer, assister, goal_desc, assist_type, penalty, own_goal, nun_scorer / nun_assist_other / nun_self_assist / nun_passive_for_opponent flags, raw ids) | 998 |
| tm_match_info.csv, tm_subs_nun.csv, tm_two_leg_ties.csv, tm_minutes_check.csv | match meta incl. other legs / his substitutions / two-leg ties (24 legs = 12 ties, all other legs present; Sudamericana 2018 paired manually) / API minutes vs JSON lineup+subs | 318 / 225 / 24 / 317 |
| espn/<eventId>.json.gz, espn/index.json, espn_tm_map.csv | ESPN summaries + TM<->ESPN map (score mismatch only for 2 shoot-out games) | 309 |
| espn_events.csv | every ESPN scoring keyEvent (date, competition, opponent, minute, team, scorer, assister, type, eventId, tm_gameId, text) | 927 |
| espn_nun_check.csv, espn_nun_roster.csv, espn_commentary_nun.csv | per TM goal/assist ESPN status / his ESPN roster rows (starter = TM in all 292) / commentary goal lines | 172 / 292 / 143 |
| **nun_goal_assist_events.csv** | every TM goal (120) and assist (52) with ESPN keyEvent + commentary status | 172 |
| **nun_assists_all.csv** | every TM assist: TM type, ESPN keyEvent/commentary, web check, `sources_naming_nunez`, flag `ONE SOURCE (TM only)` / `TM + web only` | 52 |
| web_checks.csv | web second-source checks | 15 |
| wiki/, wiki_career.csv, tm_vs_wiki.csv | en/es rows per club-season; TM vs en vs es per club-season | 25 / 11 |
| ranks_elo_check.txt | opponents of every G/A game + every non-league game vs elo/opponent_elo_by_team_season.csv (+aliases): HIT 122, MISS 14 | 136 |
| ranks.txt, tables/ | `league|season|rank|teams|team|source` for the 14 MISS opponent-seasons (Uruguay 2018/2019 stage + aggregate tables, Segunda 2019-20, Belgium 2020-21, Scotland 2020-21, Liga Portugal 2 2020-21/2021-22, League One 2022-23, UAE 2025-26) | 19 |
| tm_honours.html.gz, honours.csv | TM honours | 32 |
| career.txt, discrepancies.txt | stints, tiers, stages, first/last games, finals; D1-D11 | |
| tm_club_names.csv, tm_player_names.csv, wikidata.json.gz, scripts/ | (scripts adapted from players/richarlison collector: g2, copyapi, fetchapi, tmbuild, espn, espnparse, assists, assistsall, minchk, cmpwiki, eloc, st, honours) | |

## Totals by club (senior official games): games / goals / assists
| Club | TM | en.wiki apps/goals | es.wiki apps/goals/assists | ESPN |
|---|---|---|---|---|
| Peñarol 2017-19 (Uru 1st tier) | 22 / 4 / 1 (1,200 min) | 22 / 4 | 22 / 4 / 1 | 22 games found, score only: 0/4 goals, 0/1 assists checkable (web confirms the 4 goals) |
| Almería 2019-20 (Segunda, tier 2) | 32 / 16 / 3 (2,613 min; 5 pen) | 32 / 16 | 32 / 16 / 3 | 32; 16/16 goals; 0/3 assists (no assister data) |
| Benfica 2020-22 | 85 / 48 / 16 (5,555 min; 6 pen) | 85 / 48 | 85 / 48 / 15 | 77 (8 cup games missing); 43/43 goals in covered games; 15/16 assists |
| Liverpool 2022-25 | 143 / 40 / 26 (7,430 min; 1 pen) | 143 / 40 | 143 / 40 / 23 | 143; 40/40; 22/26 (4 = PK won x3 + OG-induced) |
| Al-Hilal 2025-26 | 24 / 9 / 5 (1,667 min) | 24 / 9 | 24 / 9 / 5 | 24; 9/9; 1/5 (ksa.1 no assister data) |
| Al-Diriyah 2026- (loan) | 11 / 3 / 1 (912 min; 1 pen) | 10 / 3 (to 2026-10-30) | 10 / 3 / 1 | 11; 3/3; 0/1 |
| **Total** | **317 / 120 / 52** (19,377 min; 13 pen goals; 0 own goals) | 316 / 120 | 316 / 120 / 48 | 309 games; 111 of 111 goals in covered games with events; 38 of 52 assists |
Per competition (TM g/G/A): Peñarol URUC 10/1/0, URUI 4/3/1, URUP 1/0/0, CS 2/0/0, CLI 5/0/0; Almería ES2 30/16/2, ES1P 2/0/1; Benfica PO1 57/32/14, CL 10/6/0, CLQ 1/0/0, EL 7/5/1, Taça de Portugal 6/3/0, Taça da Liga 3/2/1, Supertaça 1/0/0; Liverpool GB1 95/25/16, CL 17/5/1, EL 10/5/1, CGB 13/2/6, FAC 7/2/2, Community Shield 1/1/0; Al-Hilal SA1 16/6/4, ACLE 6/3/1, King's Cup 2/0/0; Al-Diriyah SA1 11/3/1.
Red cards (TM): 2020-01-26 Elche (yellow-red), 2022-08-15 Crystal Palace.

## Assists (52 TM) - types and second sources
- TM types: Pass 38, Penalty: Fouled player 4, Cross 3, Header 3, blank 3, Shot on goal 1 (= 2023-09-03 Aston Villa Matty Cash own goal).
- ESPN keyEvent/commentary name Núñez on 38. **TM only (9)**: 4 PK won (Braga 2021 Taça da Liga, Man City 2024, Tottenham 2025 EFL Cup, Southampton 2025), Aston Villa 2023 own goal (ESPN: Cash OG, no assister), Defensor 2018 (web: build-up not described), Extremadura 2020 (no web source naming assister), Al-Riyadh 2026 (one web source, Sportsdunia), NEOM 2026 (one publisher, foot-africa). **TM + web, no ESPN (5 flagged 'TM + web only' incl. 2 above with weaker web)**: Mirandés 2020, Girona 2020, Al-Ahli 2025, Al-Ettifaq 2025, Al-Kholood 2025.
- Not in TM but named by ESPN/web: none found (ESPN has no assisters for uru.1/esp.2/ksa.1).
- Goals TM gives him that another source gives elsewhere: 2021-12-15 Covilhã 73' (DN: own goal by Léo; Sofascore/FotMob/gioscore summaries: Darwin). Vice versa: none.
- TM self-assist fields on 2 of his own penalties (Ponferradina 2019, Arouca 2022), not in TM assist totals.

## Gaps
- No TM HTML reports; no FotMob. ESPN: 8 Portuguese cup games missing, Uruguay (15) score only -> web summaries used for goals there; assisters for Uruguay/Segunda/Saudi rely on TM + web.
- Peñarol reserve/youth: nothing in TM (not collected elsewhere).
- ranks: all 14 MISS opponent-seasons have lines; Uruguay given per stage + aggregate (pick later).
- Raw folder ~18 MB.
