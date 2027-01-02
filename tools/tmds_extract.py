#!/usr/bin/env python3
"""공개 데이터셋 transfermarkt-datasets(CC0, duckdb)에서 한 선수의 경기·골·도움을 csv로 뽑는다.
사용: python3 -I tools/tmds_extract.py <duckdb 경로> <TM 선수 id> <출력 폴더>
Transfermarkt에 접속하지 않는다. 분은 정규시간 추가시간이 90(또는 45)으로 잘려 있으므로 min_capped=1 행은 다른 출처로 확인한다."""
import csv, os, sys
import duckdb
db, pid, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)
c = duckdb.connect(db, read_only=True)
cn = {str(a): b for a, b in c.execute("select club_id,name from clubs").fetchall()}
apps = c.execute("""select a.date,a.game_id,a.competition_id,g.season,g.round,a.player_club_id,g.home_club_id,g.away_club_id,
 g.home_club_name,g.away_club_name,g.home_club_goals,g.away_club_goals,g.aggregate,a.minutes_played,a.goals,a.assists,a.red_cards,g.url,
 g.home_club_position,g.away_club_position
 from appearances a left join games g on cast(g.game_id as varchar)=cast(a.game_id as varchar) where a.player_id=? order by a.date""", [pid]).fetchall()
nat = {r[0] for r in c.execute("select competition_id from competitions where type='national_team_competition'").fetchall()} | {'FIWC', 'AFCN'}
G, V = [], []
for r in apps:
    (d, gid, comp, sea, rnd, club, h, a, hn, an, hg, ag, agg, mins, gl, ast, red, url, hp, ap) = r
    if comp in nat:
        continue
    home = str(club) == str(h)
    hn, an = hn or cn.get(str(h), ''), an or cn.get(str(a), '')
    us, them = (hg, ag) if home else (ag, hg)
    opp = an if home else hn
    lu = c.execute("select type,position from game_lineups where cast(game_id as varchar)=? and player_id=?", [str(gid), pid]).fetchall()
    sub = c.execute("select minute,player_id,player_in_id from game_events where cast(game_id as varchar)=? and type='Substitutions' and (player_id=? or player_in_id=?)", [str(gid), pid, pid]).fetchall()
    G.append([d, sea, comp, rnd, 'H' if home else 'A', hn if home else an, opp, us, them, agg, mins, lu[0][0] if lu else '', lu[0][1] if lu else '',
              ';'.join(str(s[0]) for s in sub if s[2] == pid), ';'.join(str(s[0]) for s in sub if s[1] == pid), gl, ast, red, gid, ap if home else hp])
    if not (gl or ast):
        continue
    ev = c.execute("""select e.minute,e.club_id,e.player_id,e.player_assist_id,e.description,p.name,q.name from game_events e
      left join players p on p.player_id=e.player_id left join players q on q.player_id=e.player_assist_id
      where cast(e.game_id as varchar)=? and e.type='Goals' order by e.minute""", [str(gid)]).fetchall()
    n = sum(1 for e in ev if str(e[1]) == str(club)); ok = n == us and len(ev) == us + them
    f = g2 = 0
    for i, e in enumerate(ev):
        mine = str(e[1]) == str(club)
        kind = 'goal' if e[2] == pid and 'Own-goal' not in (e[4] or '') else 'own' if e[2] == pid else 'assist' if e[3] == pid else ''
        tie = any(j != i and x[0] == e[0] for j, x in enumerate(ev))
        if kind:
            V.append([d, comp, opp, kind, e[0], int(e[0] in (45, 90, 105, 120)), f, g2, int(ok), int(tie), int('Penalty' in (e[4] or '')), e[5], e[6], e[4], f'{us}-{them}', gid])
        if mine: f += 1
        else: g2 += 1
def w(n, head, rows):
    with open(os.path.join(out, n), 'w', newline='', encoding='utf-8') as fh:
        x = csv.writer(fh); x.writerow(head); x.writerows(rows)
w('ds_games.csv', 'date,season,comp,round,ha,team,opp,gf,ga,aggregate,min,lineup,position,sub_in,sub_out,goals,assists,red,game_id,opp_position_then'.split(','), G)
w('ds_events.csv', 'date,comp,opp,type,minute,min_capped,gf_before,ga_before,score_ok,same_minute,pk_word,scorer,assister,description,final,game_id'.split(','), V)
print(pid, '경기', len(G), '골', sum(x[15] or 0 for x in G), '도움', sum(x[16] or 0 for x in G), '| 사건: 골', sum(v[3] == 'goal' for v in V), '도움', sum(v[3] == 'assist' for v in V),
      '스코어 불일치', sum(not v[8] for v in V), '추가시간 확인 필요', sum(v[5] for v in V))
