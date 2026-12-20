// Step 35 score (20 Dec 2026): official Al Kamel files for the Jeddah E-Prix race 1, Season 2026-27 (Gen4). Parsed lap rows only
// (car, lap, time, pit flag, flag columns); no raw file is stored (rule 2.9). Needs network: run in GitHub Actions.
// Out: fe-jeddah-r1-rows.json {sessions:[{name, file, rows}], index, log}
import {writeFileSync} from 'node:fs';
import {officialArchive, officialSource, textOf} from '../../../worker/official.js';
import {parseCsv} from './build-endurance.mjs';
const log = [], index = [], sessions = [], list = async id => { for (let i = 0; ; i++) { try { return await officialArchive('formula-e', id); } catch (e) { if (i >= 2) { log.push(`${id}: ${e.message}`); return {catalogs: [], files: []}; } } } };
const season = (await list()).catalogs.find(c => /2026-27/.test(c.name)); if (!season) throw new Error('no 2026-27 season');
const events = (await list(season.id)).catalogs; index.push({season: season.name, events: events.map(e => e.name)});
const ev = events.find(e => /jeddah/i.test(e.name) && !/testing/i.test(e.name)) || (() => { throw new Error('no Jeddah event yet: ' + events.map(e => e.name).join(' | ')); })();
const walk = async (id, path) => { const l = await list(id); for (const c of l.catalogs) await walk(c.id, [...path, c.name]);
  for (const f of l.files) { index.push({path: path.join(' / '), title: f.title}); const p = path.join(' / ');
    if (!(/qualif|duel|race/i.test(p)) || !(f.format === 'csv' || /\.csv$/i.test(f.url)) || !/analysis|classification/i.test(f.title)) continue;
    try { const rows = parseCsv(textOf(await officialSource(f.url)));
      const keep = Object.keys(rows[0] || {}).filter(k => /^(NUMBER|DRIVER_NUMBER|DRIVER_NAME|DRIVER|LAP_NUMBER|LAP_TIME|LAP_IMPROVEMENT|CROSSING_FINISH_LINE_IN_PIT|PIT_TIME|FLAG_AT_FL|S1|S2|S3|POSITION|STATUS|LAPS|TOTAL_TIME|FL_TIME|BEST_LAP|FASTEST_LAP)$/i.test(k.trim()));
      sessions.push({name: p, file: f.title, columns: keep, rows: rows.map(r => Object.fromEntries(keep.map(k => [k.trim(), r[k]])))}); }
    catch (e) { log.push(`${p} ${f.title}: ${e.message}`); } } };
await walk(ev.id, [ev.name]);
writeFileSync('fe-jeddah-r1-rows.json', JSON.stringify({event: ev.name, sessions, index, log}, null, 1));
console.log(ev.name, sessions.map(s => `${s.name} | ${s.file}: ${s.rows.length}`).join('\n'), log.join('\n'));
