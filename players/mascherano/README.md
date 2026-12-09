# Javier Mascherano (mascherano) - raw data

TM id: 19981   (final_scores spec suggestion: mascherano:<prefix>:19981)
ESPN athlete id: 40380 · Wikidata Q161571
Data cutoff: 2026-12-07. Retired 2020-11-15 (announced after the game). Last official game: 2020-11-15 Copa de la Liga Profesional, Estudiantes 0-1 Argentinos Juniors (TM game 3481621), 90 min.
Collected 2026-12-09 (round 27). Not used: FotMob, zerozero, ogol, worldfootball, 11v11, fbref, sofascore (banned); TM HTML pages including honours (JSON API only, so honours.csv comes from en.wiki); meutimao.com.br (Cloudflare check, not attempted); futpedia.globo.com (unreachable, 502); clubelo (unreachable).

## Totals (senior first team, official)
| Club | TM games/goals/assists/min | en.wiki apps/goals | es.wiki | ESPN / other |
|---|---|---|---|---|
| River Plate 2003-05 | 71/1/3/5636 | 71/1 | 72 | 61 games mapped |
| Corinthians 2005-06 | 25/0/1/1988 | 33/0 | 31 | Goal.com 26 (18 BRA, 5 CLI, 3 Paulista) |
| West Ham 2006-07 | 7/0/0/394 | 7/0 | - | 7 mapped |
| Liverpool 2007-10 | 139/2/7/11676 | 139/2 | 139/3 | lfchistory 139 |
| Barcelona 2010-18 | 334/1/8/26787 | 334/1 | 334/1 | - |
| Hebei China Fortune 2018-19 | 54/1/10/4794 | 54/1 | 51 | 53 CSL rosters |
| Estudiantes 2019-20 | 11/0/1/990 | 11/0 | 11 | all mapped |
| Total | 641/5/30/52265 | 649/5 | 645/6 | ESPN 621 of 641 mapped |

Reserve/youth: TM performance-game has no reserve or youth rows (tm_games_youth_reserve.csv is only a note). The Paulista state championship is in tm_games.csv under its competition name (TM BCP1).

## Files (raw/)
- tm_performance_game.json.gz (1195 entries), tm_games_all.csv, tm_games.csv (641 played, with local date/tz), tm_api_games/ (641 game JSONs; 491 copied from other players' bulk files, see tm_api_games_copied_from.csv), tm_api_games_unplayed/ (19 other legs)
- tm_events.csv (2104), tm_match_info.csv (660), tm_subs_mascherano.csv (130), tm_two_leg_ties.csv (128) + _extra (38), tm_minutes_check.csv (641; 11 flagged, see discrepancies D9), tm_club_names.csv, tm_player_names.csv
- espn/ (event JSON gz + index), tm_espn_map.csv (621), espn_events.csv (1990), espn_mascherano_roster.csv (621), espn_mascherano_check.csv (35), espn_corinthians_2006.csv (47), espn_copied_from.csv
- lfchistory/ (139 pages gz), lfchistory_events.csv (381), lfchistory_mascherano.csv (139)
- wiki/ (en/es/pt), wiki_career.csv, tm_vs_wiki.csv, honours.csv (16, from en.wiki)
- web/ (Pagina/12 articles), web_checks.csv (19 web confirmations), tables/ (RSSSF, en.wiki Paraguay tables)
- ranks.txt, ranks_elo_check.txt (133 HIT / 15 MISS), shared_games_check.csv (497), career.txt, discrepancies.txt
- scripts/ (collection/parse scripts)

## Gaps
- Corinthians: en.wiki 33 vs TM 25 vs Goal.com 26 (D1-D4). 2005 Série A line-ups not found for 07-24 Vasco and 07-31 Santos (annulled).
- ESPN 2009-10 Liverpool PL summaries are corrupt (D7); lfchistory is the second source there.
- 2018-05-02 Chinese FA Cup (goal, penalty rebound): no ESPN; web text only. Round to check (G5).
- Ranks unresolved: Tigres Clausura 2006, CD Olmedo 2005; Santos Laguna Clausura 2004 computed by me.
