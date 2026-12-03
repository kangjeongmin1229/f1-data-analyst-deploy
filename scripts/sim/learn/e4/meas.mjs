// E4: measured top-3 quali speed traces (step 32 traces, aligned to the model grid by step 32's shift), per track-year. Run from the X2 commit.
import {writeFileSync} from 'node:fs';
const R = process.cwd() + '/scripts/sim/learn/';
const S = await import(R + 'step32-loto.mjs'), {regrid, deriv} = await import(R + 'step32-process.mjs'), {USED} = await import(R + 'step32-forward.mjs');
const T = ['catalunya', 'monza', 'mexico-city', 'zandvoort', 'las-vegas'], out = {};
for (const e of S.EV) { if (!T.includes(e.track) || e.year > 2025 || e.rank > 3) continue; const k = USED[S.keyOf(e)]; if (k == null) continue;
  const a = regrid(e.n, e.xs, e.sp.map(x => x * k)), {vf} = deriv(a, e.ds), v = new Array(e.n);
  for (let i = 0; i < e.n; i++) v[((i - e.shift) % e.n + e.n) % e.n] = vf[i]; // model index
  (out[e.track + '|' + e.year] ??= {ds: e.ds, n: e.n, laps: []}).laps.push({rank: e.rank, key: S.keyOf(e), v: v.map(x => +x.toFixed(3))}); }
writeFileSync(process.argv[2], JSON.stringify(out)); console.log(Object.entries(out).map(([k, o]) => k + ':' + o.laps.length).join(' '));
