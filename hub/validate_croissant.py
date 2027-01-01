"""Load all records from the curated JSON-LD using local files only."""
import csv
from pathlib import Path
import json
from importlib.metadata import version
import mlcroissant as mc

metadata=Path(__file__).resolve().parent/'dataset'/'croissant.json'
spec=json.loads(metadata.read_text())
paths={s["@id"]:metadata.parent/s["contentUrl"] for s in spec["distribution"]}
data=mc.Dataset(metadata,mapping=paths)
n=0
for rs in spec["recordSet"]:
    path=paths[rs["field"][0]["source"]["fileObject"]["@id"]]
    with path.open(newline='',encoding='utf-8-sig') as f:
        count=sum(1 for r in csv.DictReader(f))
    found=0
    for row in data.records(rs["@id"]):
        assert len(row)==len(rs["field"]),(rs["name"],len(row),len(rs["field"]))
        found+=1
    assert found==count,(rs["name"],found,count)
    print(rs["@id"],found,flush=True)
    n+=1
print('VALID',n,version('mlcroissant'))
