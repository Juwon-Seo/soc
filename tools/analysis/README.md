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
