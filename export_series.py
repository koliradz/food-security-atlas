"""Rebuild indicator-level CSV links after refreshing the source extracts."""
from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
out = base / "indicators"
out.mkdir(exist_ok=True)

def read(name):
    return pd.read_csv(base / "snapshot" / (name+".csv"), dtype=str, keep_default_na=False)

def save(name, frame):
    assert not frame.empty
    frame.to_csv(out / (name+".csv"), index=False)
    print(name,len(frame))

fsi=read("fsi")
for key, phrase in {"gdp":"Gross domestic","pou":"undernourishment","fies":"the total population",
                    "fies-female":"the female adult","fies-male":"the male adult"}.items():
    rows=fsi[fsi.Item.str.contains(phrase,regex=False)]
    assert rows.Item.nunique()==1
    save(key,rows)
diet=read("diet")
save("diet-ppp",diet[diet.UNIT_MEASURE_LABEL=="PPP dollars per person per day"])
rulis=read("rulis")
for code in ["24243","24246","24233","24234","24216"]:
    save("rulis-"+code,rulis[rulis["Indicator Code (FAO)"]==code])
