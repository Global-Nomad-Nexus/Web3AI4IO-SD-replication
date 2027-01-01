"""Conditional activity at the tracked venues, sampled tokens equally weighted.
Day one exposures exclude the entire creation transaction. Days two and three
are distinct 24-hour intervals. Null percentages indicate empty denominators.
Run from the repository root using: python3 continuation.py --output continuation.json
"""
from pathlib import Path
import csv, json, argparse
from collections import defaultdict


def summarize(file):
    groups = defaultdict(dict)
    with Path(file).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = row["chain"], row["series_id"]
            h = int(row["age_h"])
            if h in groups[key] or h not in {24,48,72}:
                raise ValueError("Duplicate or unexpected checkpoint")
            if any(row[k] not in {"yes","no"} for k in ("active","active_ex_creation","ever","ever_ex_creation")):
                raise ValueError("Unresolved indicator")
            groups[key][h] = row
    chains = ("solana", "base", "bsc")
    data = {key: [] for key in ("all", *chains)}
    for (chain, series), rows in groups.items():
        if set(rows) != {24,48,72}:
            raise ValueError("Missing checkpoint for " + series)
        raw = tuple(rows[h]["active"]=="yes" for h in (24,48,72))
        post = tuple(rows[h]["active_ex_creation"]=="yes" for h in (24,48,72))
        entry = rows[24]["creation_trade"]=="1"
        if raw[1:]!=post[1:] or raw[0]!=(entry or post[0]):
            raise ValueError("Inconsistent creation logic")
        for i,h in enumerate((24,48,72),1):
            if any((rows[h][k]=="yes")!=any(v[:i]) for k,v in (("ever",raw),("ever_ex_creation",post))):
                raise ValueError("Cumulative count disagrees")
        for key in ("all",chain):
            data[key].append((entry,raw[0],*post))
    out = {}
    for chain, x in data.items():
        if len(x) != (210 if chain=="all" else 70):
            raise ValueError("Unexpected number of tokens")
        def rate(condition, outcome):
            rows=[v for v in x if condition(v)]
            y=sum(outcome(v) for v in rows)
            return {"active":y, "n":len(rows), "pct":round(100*y/len(rows),3) if rows else None}
        s = dict(n=len(x), creation=sum(v[0] for v in x), day1_raw=sum(v[1] for v in x),
                 daily_ex_creation=[sum(v[i] for v in x) for i in (2,3,4)],
                 ever72_raw=sum(any((v[1],v[3],v[4])) for v in x),
                 ever72_ex_creation=sum(any(v[2:]) for v in x))
        for flag, label in ((True,"yes"),(False,"no")):
            s["day1_ex_creation_"+label]={
                "day2":rate(lambda v:v[2]==flag, lambda v:v[3]),
                "day3":rate(lambda v:v[2]==flag, lambda v:v[4]),
                "day2_or_3":rate(lambda v:v[2]==flag, lambda v:v[3] or v[4])}
            s["day2_"+label]={"day3":rate(lambda v:v[3]==flag,lambda v:v[4])}
        out[chain]=s
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=Path("hub/dataset/products/token_age.csv"))
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    result=json.dumps(summarize(args.input),separators=(",",":"))+"\n"
    if args.output:
        args.output.write_text(result,encoding="utf-8")
    else:
        print(result,end="")
