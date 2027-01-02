# 분석 페이지(클럽 SOC 분석) 데이터 만들기

게시본: https://claude.ai/artifact/YJYbRydMGiNMkv6JNUMLRn (Dashboard 형식, 데이터는 업로드한 JSON 파일)

1. `python3 tools/build.py` 로 dist/club-soc.html 을 만든 뒤
   `NODE_PATH=$(npm root -g) node tools/analysis/extract.js dist/club-soc.html <작업폴더>/all.json`
   (계산기의 pStats·value 결과를 선수별로 뽑음)
2. `python3 tools/analysis/make_files.py <작업폴더>/all.json <작업폴더>` → players.json · seasons150.json · son_seasons.json
   (파일 안 '계산기 vX' 문구와 선수 수는 고쳐서 쓴다)
3. 게시본의 league5s.json(5대 리그 5시즌 추정, 고정)을 <작업폴더>에 받아 두고
   `python3 tools/analysis/calib5.py <작업폴더>` → calib5.json(뒤에 {rows, meta} 로 감쌈)
4. 네 파일을 게시본 자산으로 올리고 datasets/<id> 의 source.url·updated 를 바꾼 뒤,
   페이지 글 속 고정 숫자(선수 수, 계산기 버전·날짜, 손흥민 순위 문장, 왼쪽 윙어 인원 등)를 고친다.

## 5대 리그 표본 세부 포지션(2026-12-02)
`fetch_positions.py`: Transfermarkt API로 5대 리그 구단 시즌 명단(club/{id}/squad?season=Y, 구단 번호는 players/*/raw/tm_games*.csv의 상대 팀에서 모음)과 선수 주 포지션(players?ids[]=)을 받음. HTML 페이지(kader)는 405로 막혀 쓰지 않음.
league5s.json 의 position 은 이 주 포지션으로 다시 나눈 8개(중앙 공격수·윙어·공격형 MF·중앙 MF·수비형 MF·풀백·센터백·골키퍼, 짝 없는 행은 '분류 안 됨'), 예전 6개는 position_old.
포지션 기준 비율(중앙 공격수 100): 윙어 75 · 공격형 MF 70 · 중앙 MF 35 · 수비형 MF 20 · 풀백 20 · 센터백 15 (사용자 결정, 분석 페이지 참고용 · 계산기의 공격수 환산 SOC는 v1.333에서 뺌)

## 페이지 본문 사본(2026-12-11)
`page.html`은 게시본 `files/index.html`(데이터베이스 문서)의 사본이다. 페이지를 고칠 때는 게시본을 다시 읽어 최신본에서 시작하고, 고친 뒤 이 사본도 바꾼다.
대시보드 안에서는 `position: fixed`가 페이지와 함께 스크롤되므로, 화면 구석에 붙는 요소(맨 위로 버튼)는 `position: sticky`로 만든다.
