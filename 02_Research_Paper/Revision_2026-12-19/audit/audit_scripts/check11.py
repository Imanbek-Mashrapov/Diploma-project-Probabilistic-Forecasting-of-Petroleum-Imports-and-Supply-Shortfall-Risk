import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
from Models import evaluate as E, metrics as mt
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
ev = d[d.evaluation]
for ref in ["lgbm_local","ets","mean12","snaive"]:
    for col in ["ase","pinball"]:
        c, diff = E._diff_series(ev, "lgbm_global", ref, "m3", col)
        rel, ma, mb = E._relative(c, "lgbm_global", ref, col)
        t = mt.hln_test(diff.to_numpy(), 3); ci = E._bootstrap_rel(c, "lgbm_global", ref, col)
        print(f"panel h=3 global LGBM vs {ref:10s} {col:7s}: rel {rel:+.3f} CI [{ci[0]:+.3f},{ci[1]:+.3f}] p1={t['p_one_sided']:.3f} cases={len(c)//2}")
