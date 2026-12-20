import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
from Utils.config import load_settings
from Models import panel as pn
st = load_settings(); ser = pn.series_table(st); mon = pn.monthly_panel(st, ser)
a = mon[mon.series_id=="AZE:gasoline"].set_index("month").import_mass_t
print(a.describe()); print((a/1000).round(2).to_string()[:3000])
