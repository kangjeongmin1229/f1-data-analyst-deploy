# E4 (report-only): C-F1 model vs measured top-3 quali (mean speed trace) per track-year: cumulative Δt, segments between straight ends,
# apex speeds per official corner, straight-end speeds, braking points. Model label: model; measured: step 32 traces (FastF1 via TracingInsights).
import json, sys, numpy as np
M = json.load(open('./meas.json')); P = json.load(open('./model.json'))
def circ(a, i, w): n = len(a); return [a[(i + j) % n] for j in range(-w, w + 1)]
res = {}
for key, m in M.items():
    ds, n = m['ds'], m['n']; V = np.array([[x if x is not None else np.nan for x in l['v']] for l in m['laps']], float)
    vm = np.nanmean(V, axis=0); vm = np.where(np.isnan(vm), np.interp(np.arange(n), np.where(~np.isnan(vm))[0], vm[~np.isnan(vm)]), vm)
    p = P[key]; vp = np.array(p['v']); s = np.arange(n) * ds
    dt = np.cumsum(ds / vp - ds / vm)  # + = model slower
    k = lambda v: v * 3.6
    # straight-end peaks: max within ±150 m and a drop of ≥ 20 km/h within the next 400 m
    w = int(150 / ds); peaks = [i for i in range(n) if vm[i] == max(circ(vm, i, w)) and min(circ(vm, i + int(200 / ds), int(200 / ds))) < vm[i] - 20 / 3.6]
    peaks = sorted(set(peaks)); cl = []
    for i in peaks:  # one peak per plateau: merge peaks within 300 m, keep the last sample (start of braking)
        if cl and (i - cl[-1]) * ds < 300: cl[-1] = i
        else: cl.append(i)
    if len(cl) > 1 and (cl[0] + n - cl[-1]) * ds < 300: cl.pop(0)
    peaks = cl; segs = []
    for a, b in zip(peaks, peaks[1:] + [peaks[0] + n]):
        idx = np.arange(a, b) % n; imin = idx[np.argmin(vm[idx])]
        jm = (np.arange(a - int(100 / ds), a + int(100 / ds) + 1)) % n; ipm = jm[np.argmax(vp[jm])]
        bpm = next((int(i) % n for i in range(a, b) if vm[i % n] < vm[a] - 5 / 3.6), None); bpp = next((int(i) % n for i in range(ipm, ipm + (b - a)) if vp[i % n] < vp[ipm] - 5 / 3.6), None)
        d = lambda i0, i1: float(np.sum((ds / vp - ds / vm)[np.arange(i0, i1 if i1 > i0 else i1 + n) % n]))
        cs = [c for c in p['corners'] if (c['s'] - a * ds) % (n * ds) < (b - a) * ds]
        corners = []
        for c in cs:
            ic = int(round(c['s'] / ds)) % n; ww = np.arange(ic - 8, ic + 9) % n
            corners.append({'T': f"T{c['number']}{c['letter']}", 's': c['s'], 'apexMeas': round(k(vm[ww].min()), 1), 'apexModel': round(k(vp[ww].min()), 1)})
        segs.append({'from_s': round(a * ds), 'to_s': round((b % n) * ds), 'corners': corners, 'dt': round(d(a, b % n), 3), 'dtBrake': round(d(a, imin), 3), 'dtExit': round(d(imin, b % n), 3),
            'vEndMeas': round(k(vm[a]), 1), 'vEndModel': round(k(vp[ipm]), 1), 'brakeMeas_s': None if bpm is None else round(bpm * ds), 'brakeModel_s': None if bpp is None else round(bpp * ds),
            'brakeShift_m': None if bpm is None or bpp is None else round(((bpp - bpm + n // 2) % n - n // 2) * ds)})
    res[key] = {'laps': len(m['laps']), 'ranks': [l['rank'] for l in m['laps']], 'lapMeas': round(float(np.sum(ds / vm)), 3), 'lapModel': round(float(np.sum(ds / vp)), 3), 'dtLap': round(float(dt[-1]), 3), 'segments': segs,
        'grip': p.get('grip'), 's': s.tolist(), 'vMeas': (vm * 3.6).round(1).tolist(), 'vModel': (vp * 3.6).round(1).tolist(), 'dtCum': dt.round(4).tolist(), 'corners': p['corners']}
json.dump(res, open('./e4.json', 'w'))
for key, r in res.items():
    print(f"\n{key} laps {r['laps']} ranks {r['ranks']} lap meas {r['lapMeas']} model {r['lapModel']} Δ {r['dtLap']:+.3f} grip {r['grip']}")
    for g in r['segments']:
        print(f"  {g['from_s']:>5}-{g['to_s']:>5} {','.join(c['T'] for c in g['corners']):<14} Δt {g['dt']:+.3f} (brake {g['dtBrake']:+.3f} exit {g['dtExit']:+.3f}) vEnd {g['vEndMeas']}/{g['vEndModel']} brk Δ {g['brakeShift_m']} m apex " + ' '.join(f"{c['T']}:{c['apexMeas']}/{c['apexModel']}" for c in g['corners']))
