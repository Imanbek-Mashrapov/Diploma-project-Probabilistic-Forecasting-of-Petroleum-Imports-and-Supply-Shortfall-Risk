import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
from Models import evaluate as E, metrics as mt
A = sys.argv[1]
s = pd.read_parquet(A + "/scored.parquet")
d = s[(s.origin >= "2023-01-01") & s.target.notna()]
ev = d[d.evaluation]
acc = E.accuracy_table(ev, E.MAIN)
print(acc.pivot(index="model", columns="task", values="MASE").round(3))
print(acc[acc.task=="m3"].set_index("model")[["pinball","cover80","cover95","width80","n"]].round(3))
# pinball decomposition by level for m3 common cases
c = E.common(ev[ev.task=="m3"], E.MAIN)
QC = ["q025","q100","q500","q900","q975"]
for suf, cols in (("conf",[q+"_c" for q in QC]),("raw",QC)):
    rows=[]
    for mdl,g in c.groupby("model"):
        t = np.expm1(g[cols].to_numpy()+g.level.to_numpy()[:,None]).clip(min=0)
        a = g.actual_t.to_numpy()[:,None]; diff=a-t
        L = np.maximum(mt.LEVELS*diff,(mt.LEVELS-1)*diff)/g.scale.to_numpy()[:,None]
        per = L.mean(axis=0)
        rows.append([mdl,*per, L.mean(), np.median(L.mean(axis=1)), g.ase.mean(), np.median(g.ase)])
    print(suf); print(pd.DataFrame(rows,columns=["model","l025","l100","l500","l900","l975","pinball","pin_median","MASE","ASE_median"]).round(3))
