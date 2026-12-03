# E4 stacked charts: speed, Δspeed, cumulative Δt, longitudinal accel; shared x (distance from the model grid start), official corner numbers.
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = json.load(open('e4.json')); pick = {'catalunya': '2025', 'monza': '2025', 'mexico-city': '2024', 'zandvoort': '2025', 'las-vegas': '2024'}
dec = {}
for k, r in R.items():
    s = np.array(r['s']); vm = np.array(r['vMeas']) / 3.6; vp = np.array(r['vModel']) / 3.6; ds = s[1] - s[0]
    ax_ = lambda v: v * np.gradient(v, ds) / 9.81
    am, ap = ax_(vm), ax_(vp); dec[k] = (round(-np.percentile(am, 1), 2), round(-np.percentile(ap, 1), 2), round(np.percentile(am, 99), 2), round(np.percentile(ap, 99), 2))
    t, y = k.split('|')
    if pick[t] != y: continue
    f, A = plt.subplots(4, 1, figsize=(15, 11), sharex=True, gridspec_kw={'height_ratios': [3, 1.4, 1.4, 1.6]})
    A[0].plot(s, r['vMeas'], c='k', lw=1.3, label=f"measured top-3 mean (n={r['laps']}, ranks {r['ranks']})"); A[0].plot(s, r['vModel'], c='tab:red', lw=1.1, label='C-F1 model (run 46088641584)')
    A[0].set_ylabel('speed km/h'); A[0].legend(loc='lower right', fontsize=9)
    A[1].plot(s, np.array(r['vModel']) - np.array(r['vMeas']), c='tab:purple', lw=1); A[1].axhline(0, c='grey', lw=.6); A[1].set_ylabel('Δv model−meas\nkm/h')
    A[2].plot(s, r['dtCum'], c='tab:blue', lw=1.2); A[2].axhline(0, c='grey', lw=.6); A[2].set_ylabel('cum. Δt s\n(+ = model slower)')
    A[3].plot(s, am, c='k', lw=.8); A[3].plot(s, ap, c='tab:red', lw=.8); A[3].set_ylabel('long. accel g'); A[3].set_xlabel('distance m (model grid)')
    for c in r['corners']:
        for a in A: a.axvline(c['s'], c='grey', lw=.4, ls=':')
        A[0].text(c['s'], A[0].get_ylim()[1], f"T{c['number']}{c['letter'] or ''}", ha='center', va='bottom', fontsize=8)
    for g in [g for g in ([] )]: pass
    f.suptitle(f"E4 {t} {y} quali — model lap {r['lapModel']} s vs measured mean {r['lapMeas']} s (Δ {r['dtLap']:+.3f} s). Model output, report-only.", y=.995, fontsize=11)
    A[0].set_xlim(s[0], s[-1]); f.tight_layout(); f.savefig(f'E4-{t}-{y}.png', dpi=110); plt.close(f)
json.dump(dec, open('decel.json', 'w')); print('decel p1 meas/model, accel p99 meas/model (g)'); [print(k, v) for k, v in dec.items()]
