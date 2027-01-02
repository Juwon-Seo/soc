// 클럽 SOC 계산기(dist/club-soc.html)에서 선수별 pStats·기록별 value를 직접 뽑아 all.json으로 저장
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const opt = { args: ['--no-sandbox'] };
  if (process.env.CHROME_PATH) opt.executablePath = process.env.CHROME_PATH;
  else if (fs.existsSync('/usr/bin/google-chrome')) opt.executablePath = '/usr/bin/google-chrome';
  const b = await chromium.launch(opt);
  const p = await (await b.newContext()).newPage();
  await p.route(/^https?:\/\//, r => r.abort());
  await p.goto('file://' + path.resolve(process.argv[2]), { waitUntil: 'domcontentloaded' });
  await p.waitForSelector('#tabStrip button', { timeout: 180000 });
  // 한 번에 다 넘기면 결과가 커서 실패할 수 있어 40명씩 나눠 뽑는다
  const total = await p.evaluate(() => st.players.length); const all = [];
  for (let k = 0; k < total; k += 40) all.push(...await p.evaluate(k => st.players.slice(k, k + 40).map(pl => {
    const s = pStats(pl, st.coef); const c = st.coef;
    const recs = s.L.map(({ e, r }) => { const k = pClub(pl, e.date); return { t: e.type, pk: !!e.pk, comp: e.comp, lg: e.comp === 'lg' ? String(e.lv || '').replace(/\s\d{4}.*$/, '') : '', v: r.v, S: r.S, O: r.O, C: r.C, elo: +e.elo || 0, date: e.date, season: seasonOf(e.date, k), club: CLN[k] || k }; });
    const ms = s.M.map(m => { const k = pClub(pl, m.date); return { date: m.date, season: seasonOf(m.date, k), min: +m.min || 0, club: CLN[k] || k }; });
    return { n: pl.name, id: pl.preset, pos: POS_OF[pl.preset] || '', ret: RETIRED.has(pl.preset), soc: s.soc, g: s.g, a: s.a, m: s.n, min: s.min,
      pk3: s.pk3 ? s.pk3.v : 0, pk5: s.pk5 ? s.pk5.v : 0, pk10: s.pk10 ? s.pk10.v : 0, car: s.car.v, car3: s.car.a3, car5: s.car.a5, car10: s.car.a10, hon: (typeof HON_DATA !== 'undefined' && HON_DATA[pl.preset]) || null, recs, ms };
  }), k));
  if (all.length !== total) throw new Error('선수 수 불일치');
  fs.writeFileSync(process.argv[3], JSON.stringify(all)); console.log(all.length); await b.close();
})();
