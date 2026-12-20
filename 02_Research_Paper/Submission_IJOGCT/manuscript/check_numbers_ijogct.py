"""Run Revision_2026-12-20/manuscript/check_numbers.py on the journal text. Only phrases that were cut or reworded for the journal (ALLOWED) may be missing.

usage (from this folder): "C:/Program Files/Python311/python.exe" check_numbers_ijogct.py
"""
import contextlib
import io
import re
import runpy
import sys
import warnings

import content_ijogct as C
import harvard as H

warnings.filterwarnings("ignore")
# phrase cut or reworded for the journal -> wording that must be in the text instead
ALLOWED = {"fired in 13 of 33 documented supply events": "fired in 13 of them (39%)", "by chance (12.5)": "in 12.5 pairs on average",
           "median of 93% of monthly Kyrgyz gasoline imports and 85%": "median of 93% of monthly Kyrgyz gasoline (petrol) imports and 85%"}
sys.modules["content_main"] = C
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    try:
        runpy.run_path(str(H.REV / "check_numbers.py"), run_name="__main__")
    except SystemExit:
        pass
out = buf.getvalue()
print(out)
assert "phrases confirmed" in out, "the check did not finish"
missing = set(re.findall(r"NOT FOUND: (.+)", out))
text = " ".join(x for b in C.BLOCKS if b[0] in ("p", "list") for x in ([b[1]] if b[0] == "p" else b[1]))
assert all(v in text for v in ALLOWED.values()) and "provides 33 pairs" in text and "22 series (11 per product) from 13 economies" in text and "43 monthly origins" in text
print("unexpected missing phrases:", sorted(missing - set(ALLOWED)) or "none")
sys.exit(bool(missing - set(ALLOWED)))
