// E4: C-F1 model speed per track-year on the model grid (car = calibration season car + the track row's measured mods + fitted grip;
// 2025 FIA DRS zones as the fit; env = step 32 env without its grip). Run from the C-F1 code head (wth0) with the C-F1 calibration path.
import {readFileSync, writeFileSync} from 'node:fs';
const W = process.cwd() + '/', [calPath, measPath, outPath] = process.argv.slice(2);
const {lapsimCalibration: C} = await import(calPath), {simulateLap} = await import(W + 'worker/lapsim/engine.js'), {lapsimTracks} = await import(W + 'worker/lapsim/tracks-data.js');
const {trackFromData} = await import(W + 'worker/lapsim/tracks.js'), {withGrip} = await import(W + 'scripts/sim/calibrate-lib.mjs'), {lapsimF1Zones} = await import(W + 'worker/lapsim/f1-zones-data.js');
const S = await import('./scripts/sim/learn/step32-loto.mjs'), M = JSON.parse(readFileSync(measPath, 'utf8')), out = {};
for (const key of Object.keys(M)) { const [id, y] = key.split('|'), s = C.seasons[y], t = s.tracks[id];
  const base = trackFromData(lapsimTracks[id]), z = lapsimF1Zones.tracks?.[id]?.['2025']?.zones || [];
  const track = {...base, aeroLow: z.length ? trackFromData({...lapsimTracks[id], aeroZones: z.map(q => [q.from, q.to])}, {aero: 'fia'}).aeroLow : base.aeroLow};
  let car = {...s.car}; if (t?.cdMult != null) car = {...car, cdA: car.cdA * t.cdMult, cdALow: (car.cdALow ?? car.cdA) * t.cdMult, pIce: car.pIce * t.pIceMult, ...(t.iceDensityOff ? {iceDensityOff: true} : {})};
  if (t?.lowR) car.cdALow = car.cdA * t.lowR; if (t?.drsZones) car.drsZones = t.drsZones;
  const e = S.envOf(id), env = {rho: e.rho, windSpeed: e.windSpeed, windFromDeg: e.windFromDeg, iceFactor: e.iceFactor};
  const r = simulateLap(withGrip(track, t?.grip ?? 1), car, env);
  if (r.v.length !== M[key].n) throw new Error(key + ' grid mismatch ' + r.v.length + ' vs ' + M[key].n);
  out[key] = {energy: r.energy, lap: r.lapTime, grip: t?.grip, v: Array.from(r.v, x => +x.toFixed(3)), corners: lapsimTracks[id].corners, length: lapsimTracks[id].length, realLap: t?.realLap}; }
writeFileSync(outPath, JSON.stringify(out)); for (const [k, o] of Object.entries(out)) console.log(k, 'model', o.lap.toFixed(3), 'real', o.realLap, 'grip', o.grip);
