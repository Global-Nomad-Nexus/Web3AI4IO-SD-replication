"""Read every configuration and compare its dimensions with the canonical CSV."""
import csv
from pathlib import Path
import yaml
from datasets import load_dataset, disable_progress_bars

disable_progress_bars()
base=Path(__file__).resolve().parent/"dataset"
configs=yaml.safe_load((base/"README.md").read_text().split("---")[1])["configs"]
total=0
for c in configs:
    name=c["config_name"]
    [d]=c["data_files"]
    t=load_dataset(str(base),name,split=d["split"])
    with (base/d["path"]).open(newline="",encoding="utf-8-sig") as f:
        stream=csv.reader(f)
        fields=next(stream)
        count=sum(1 for row in stream)
    assert len(t)==count and t.column_names==fields, (name,len(t),count,t.column_names,fields)
    if name=="token-age":
        assert sum(r["age_h"]==24 and r["active"]=="yes" for r in t)==168
    if name=="calendar-event":
        assert len(t.filter(lambda r:r["chain"]=="base"))==4080
    if name=="temporal-networks":
        assert sum(t["edges"])==167136
    total+=len(t)
    print(name,len(t),len(fields),flush=True)
print("All configurations checked",len(configs),total)
