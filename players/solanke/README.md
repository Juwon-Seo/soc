# Dominic Solanke (도미닉 솔란케) - raw data (collection only, no judgement)

**Transfermarkt player id: 258889** (Wikidata Q18336397, P2446 = 258889; Q-id from en.wikipedia `Dominic Solanke` action=info; `raw/wikidata.json.gz`). Confirmed: tmapi performance-game returns Chelsea 631, Vitesse 499, Liverpool 31, Bournemouth 989, Tottenham 148 (+ reserve/youth 9250, 41573, 6918, 9252, 36892; + England national teams, excluded). final_scores spec suggestion: `solanke:<prefix>:258889`.

Collected 2026-12-04. **Data cutoff 2026-12-04. ACTIVE at Tottenham Hotspur (Premier League).** **Last played game: 2026-11-29 GB1 Sunderland 0-2 Tottenham (away, TM 4899374), started, 90 min, 0 G 0 A** (2026-12-03 GB1: 'in squad', not played).
Nothing outside players/solanke/ (and own scratch dir) written; nothing committed. FotMob not called. fbref/worldfootball/zerozero/ogol/11v11/sofascore not fetched.

## Sources
- **TM**: `tmapi-alpha.transfermarkt.technology/player/258889/performance-game` (Accept: application/json; 920 entries), `clubs`/`players` name lookups, `game/<id>` JSON (Accept: */*) for **all 349 played senior club games + 5 unplayed other legs** (354 files: 145 copied read-only from other players' raw folders (`tm_api_games_copied_from.csv`), 209 fetched; one TM connection, >= 3.1 s; no 403/405/429 on tmapi). All goal/assist events from game JSON. **No TM HTML match reports.** TM HTML: honours page OK; Azerbaijan league table page answered 405 (not retried; RSSSF used).
- **Dates**: date_local = TM UTC converted to Europe/London (Chelsea, Liverpool, Bournemouth, Tottenham) / Europe/Amsterdam (Vitesse).
- **ESPN** (scoreboard date 0/+1/-1 -> summary; >= 1.05 s): **349 of 349** games found (41 copied from other players' espn folders). Leagues: eng.1 188, eng.2 88 (incl. 2 play-off games), ned.1 25, eng.league_cup 15, uefa.europa 13, eng.fa 10, uefa.champions 8 (incl. CL qualifier), uefa.super_cup 1, ned.cup 1. England/UEFA: keyEvent assister + Opta commentary. **ned.1 / ned.cup 2015-16: keyEvents without assister, no commentary.** ESPN 421361 (2016-05-01 Vitesse-Utrecht): status 'Scheduled', no score/keyEvents (roster only).
- **Wikipedia**: en `Dominic Solanke` (updated to match played 21 November 2026): `raw/wiki/en_wikitext.txt` (no assists column). No other-language wiki (English player).
- **League tables**: project file elo/league_points_other.json (read-only; Wikipedia season tables) for English/Hungarian MISS seasons; RSSSF Azerbaijan 2024-25 (`tables/rsssf_azer2025.html.gz`). en.wikipedia raw fetch answered 429 this round.
- **Web**: 2 WebSearch checks (`web_checks.csv`, summaries only; pages not fetched).

## Files (raw/)
| File | Content | Rows |
|---|---|---|
| tm_performance_game.json.gz, tm_games_all.csv | performance-game, every entry (incl. national, unplayed with participation state) | 920 |
| tm_games.csv | every played senior club game: gameId, date_utc, date_local, tz_used, season, competitionId, competition, round, club, venue, opponent, score_club_opp, score_home_away (incl. shoot-out goals), gameState, addition, isStarting, playedMinutes, goals, assists, penGoals, ownGoals, cards | 349 |
| tm_games_youth_reserve.csv, tm_games_youth_reserve_counts.csv | Chelsea U21/U19/U18, Jong Vitesse, Liverpool U21/U23 rows (same columns; team_level) / counts by season-team-competition | 53 / 12 |
| tm_api_games/<gameId>.json, tm_api_games_copied_from.csv | TM game JSON | 354 / 145 |
| tm_events.csv | every goal in those JSONs (minute, score after home-away, side, scorer, assister, goal_desc, assist_type, penalty, own_goal, sol_scorer / sol_own_goal / sol_assist_other / sol_passive_for_opponent / sol_self_assist flags, raw ids) | 1043 |
| tm_match_info.csv, tm_subs_sol.csv, tm_two_leg_ties.csv, tm_minutes_check.csv | match meta incl. other legs / his substitutions / two-leg ties (18 legs = 9 ties, all other legs present; Hoffenheim CLQ 2017 paired manually) / API minutes vs JSON lineup+subs | 354 / 176 / 18 / 349 |
| espn/<eventId>.json.gz, espn/index.json, espn_tm_map.csv | ESPN summaries + TM<->ESPN map (score mismatch: 3 shoot-out games + Utrecht 2016 no score) | 349 |
| espn_events.csv | every ESPN scoring keyEvent (date, competition, opponent, minute, team, scorer, assister, type, eventId, tm_gameId, text) | 1014 |
| espn_sol_check.csv, espn_sol_roster.csv, espn_commentary_sol.csv | per TM goal/assist ESPN status / his ESPN roster rows (starter = TM in all 349) / commentary goal lines | 150 / 349 / 148 |
| **sol_goal_assist_events.csv** | every TM goal (110) and assist (40) with ESPN keyEvent + commentary status | 150 |
| **sol_assists_all.csv** | every TM assist: TM type, ESPN keyEvent/commentary, web check, `sources_naming_nunez` (column name kept from template script = sources naming Solanke), flag | 40 |
| web_checks.csv | web second-source checks | 2 |
| wiki/, wiki_career.csv, tm_vs_wiki.csv | en rows per club-season / TM vs en per club-season | 19 / 12 |
| ranks_elo_check.txt | opponents of every G/A game + every non-league game vs elo/opponent_elo_by_team_season.csv (+aliases): HIT 103, MISS 11 | 114 |
| ranks.txt, tables/ | `league|season|rank|teams|team|source` for the 11 MISS opponent-seasons | 11 |
| tm_honours.html.gz, honours.csv | TM honours (page sections, duplicates kept) | 30 |
| career.txt, discrepancies.txt | stints, tiers, first/last games, finals, injuries; D1-D11 | |
| tm_club_names.csv, tm_player_names.csv, wikidata.json.gz, scripts/ | (scripts adapted from players/nunez collector) | |

## Totals by club (senior official games): games / goals / assists
| Club | TM | en.wiki apps/goals | ESPN |
|---|---|---|---|
| Chelsea 2014-15 (PL club; CL only) | 1 / 0 / 0 (17 min) | 1 / 0 | 1 game |
| Vitesse 2015-16 (loan, Eredivisie) | 26 / 7 / 1 (1,901 min; 2 pen) | 26 / 7 | 26; 7/7 goals; 0/1 assists (no assister data in ned.1) |
| Liverpool 2017-18 | 27 / 1 / 1 (727 min) | 27 / 1 | 27; 1/1; 1/1 |
| Bournemouth 2019-24 (incl. Championship 2020-22, tier 2) | 216 / 77 / 29 (16,745 min; 6 pen) | 216 / 77 | 216; 77/77; 28/29 (1 = opponent own goal) |
| Tottenham 2024- | 79 / 25 / 9 (5,271 min; 3 pen) | 78 / 25 (to 2026-11-21) | 79; 25/25; 9/9 |
| **Total** | **349 / 110 / 40** (24,661 min; 11 pen goals) | 348 / 110 | 349 games; 110 of 110 goals; 38 of 40 assists |
Per competition (TM g/G/A): Chelsea CL 1/0/0; Vitesse NL1 25/7/1, KNVB Cup 1/0/0; Liverpool GB1 21/1/1, CL 3/0/0, CLQ 1/0/0, CGB 1/0/0, FAC 1/0/0; Bournemouth GB1 113/28/12, GB2 86/44/16, play-off 2/0/0, CGB 8/2/0, FAC 7/3/1; Tottenham GB1 54/14/4, EL 13/5/4, CL 3/3/0, CGB 6/3/1, FAC 2/0/0, UEFA Super Cup 1/0/0.
Red cards: none. Own goal by Solanke: 2025-01-15 vs Arsenal 40'.

## Assists (40 TM) - types and second sources
- TM types: Pass 30, blank 8, Cross 1, Header 1 (= 2021-03-16 Swansea, Latibeaudiere own goal).
- ESPN keyEvent and Opta commentary name Solanke on 38. **TM only (1)**: 2021-03-16 Swansea 45+1' own goal (ESPN: OG, no assister; web: Solanke missed a header from a corner). **TM + web, no ESPN (1)**: 2015-09-20 Vitesse vs De Graafschap 21' Qazaishvili (Sports Mole; ESPN ned.1 has no assister data).
- Not in TM but named by ESPN: none.
- Goals TM gives him that ESPN gives elsewhere: none; vice versa: none.
- TM self-assist field on his own penalty 2021-10-02 vs Sheffield United (not in TM assist totals).

## Gaps
- No TM HTML reports; no FotMob. ESPN complete (349/349) but Eredivisie 2015-16 without assisters and the 2016-05-01 Utrecht game without events.
- Charlton 2026-27 rank: ongoing-season table (~2026-11-23), not the rank at game date (2026-08-26).
- Raw folder ~20 MB.
