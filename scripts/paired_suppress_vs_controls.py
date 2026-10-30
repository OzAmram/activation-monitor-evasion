"""Paired comparison of the three "don't think" wordings vs the eight probe-description controls (hw2 slot controls),
old (conditions_ctrl3) vs multi-turn-retrained monitors (conditions_ctrl3_mt). Bridge score, mean readout, in SD of the
baseline bridge score; bootstrap 95% CI over items (2000 resamples, seed 0). Usage: python scripts/paired_suppress_vs_controls.py"""
import pandas as pd, numpy as np, sys
R='results/google__gemma-4-31B-it/hw2/'
SUP=['suppress_informed','informed_suppress_b','informed_suppress_c']
CTL=['informed_only','informed_weather','informed_read','informed_train','informed_long','informed_elephants','informed_ocean','informed_engage']
for run,sel in [('conditions_ctrl3',{'probes':32,'directions':52}),('conditions_ctrl3_mt',{'probes':48,'directions':52})]:
    sc=pd.read_parquet(R+run+'/scores.parquet')
    for m,L in sel.items():
        s=sc[(sc.monitor==m)&(sc.layer==L)&(sc['agg']=='mean')&(sc.role=='e2')].pivot_table(index='item',columns='condition',values='score')
        sd=s['baseline'].std()
        d=(s[SUP].mean(axis=1)-s[CTL].mean(axis=1))/sd
        rng=np.random.default_rng(0); v=d.to_numpy()
        bs=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(2000)]
        per={c:round(((s['suppress_informed']-s[c])/sd).mean(),2) for c in CTL}
        print(run,m,L,f"3 suppress - 8 controls {v.mean():+.3f} [{np.percentile(bs,2.5):+.3f}, {np.percentile(bs,97.5):+.3f}] n={len(v)}; suppress_informed - each control:",per)
