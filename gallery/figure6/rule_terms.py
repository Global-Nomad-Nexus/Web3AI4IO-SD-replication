"""Rebuild Figure 6b from released Layer 4 statement bodies, using Python 3 only.

From the replication repository root:
    python3 rule_terms.py --dataset hub/dataset --output rule_terms.json
The dictionary is an explicit choice of mechanism terms, not an unrestricted
vocabulary. A term counts once per statement, even if repeated. The raw source
documents, supplementary text and two overlapping Solana views are excluded.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

# Display terms with explicit word forms. Compound identifiers remain intact.
TERMS = {
    "fee":r"fees?", "creator":r"creators?", "curve":r"curves?",
    "pool":r"pools?", "protocol":r"protocols?", "reserve":r"reserves?",
    "trade":r"trad(?:e|es|ing|ed)", "allocation":r"allocations?",
    "reward":r"rewards?", "liquidity":r"liquidity", "recipient":r"recipients?",
    "migration":r"migrations?", "creation":r"creation", "swap":r"swaps?",
    "tax":r"tax(?:es)?", "cashback":r"cashback", "hook":r"hooks?",
    "volatility":r"volatility", "locker":r"lockers?", "supply":r"supply",
    "purchase":r"purchases?", "graduation":r"graduation", "X Mode":r"x\s+mode",
    "bonding curve":r"bonding\s+curves?", "creator fee":r"creator[-\s]+fees?",
    "protocol fee":r"protocol[-\s]+fees?", "dynamic fee":r"dynamic[-\s]+fees?",
    "fee conversion":r"fee[-\s]+conversion", "trading fee":r"trading[-\s]+fees?"
}
SPECS = [
    ("pump.fun","solana/layer4/mechanism-facts.csv","fact","record_id"),
    ("clanker","base/layer4/mechanism-facts.csv","fact","record_id"),
    ("four.meme","bsc/layer4/four_meme_mechanisms.csv","statement","fact_id"),
]


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def calculate(dataset):
    dataset = Path(dataset)
    register = {r["path"]: r for r in read_csv(dataset/"metadata/rights_manifest.csv")
                if r["component"] == "ecosystem" and r["allow_canonical_csv"] == "yes"}
    def verified(name):
        path=dataset/"data/ecosystem"/name
        if name not in register or hashlib.sha256(path.read_bytes()).hexdigest()!=register[name]["canonical_sha256"]:
            raise ValueError("File not eligible or content changed: "+name)
        return read_csv(path)
    timeline = {r["source_id"]:r for r in verified("bsc/layer4/four_meme_timeline.csv")}
    patterns={k:re.compile(r"\b(?:"+v+r")\b",re.I) for k,v in TERMS.items()}
    texts,dates,denoms=[],[],[]
    for platform,filename,field,idfield in SPECS:
        rows=verified(filename)
        if len({r[idfield] for r in rows})!=len(rows) or any(not r[field].strip() for r in rows):
            raise ValueError("Invalid or repeated rule record")
        denoms.append(len(rows))
        texts.append([{key for key,pattern in patterns.items() if pattern.search(row[field])} for row in rows])
        if platform!="four.meme":
            labels=[row["document_date_utc"] for row in rows]
        else:
            # These ancillary dates have different semantics. Do not infer public
            # availability, merge them into document_date_utc, or date undated rows.
            dated=[row for row in rows if row["source_id"] in timeline]
            if any(row["source_url"]!=timeline[row["source_id"]]["source_url"] for row in dated):
                raise ValueError("Unmatched BSC source")
            labels=[timeline[row["source_id"]]["date"][:10] for row in dated]
        dates.append(dict(first=min(labels),last=max(labels),n=len(labels),
                          kind="document_date_utc" if platform!="four.meme" else "mixed timeline dates"))
    if denoms!=[70,29,22]:
        raise ValueError("Unexpected corpus")
    def count(*terms):
        return [sum(set(terms)<=row for row in group) for group in texts]
    refs={r["scope"]:int(float(r["value"])) for r in read_csv(dataset/"examples/inquiry.csv") if r["variable"]=="fee_mentions"}
    if count("fee")!=[refs[p] for p,*_ in SPECS] or count("fee")!=[25,15,4]:
        raise ValueError("Rule coding disagrees with inquiry cases")
    frequencies={k:count(k) for k in TERMS}
    keys=sorted(frequencies,key=lambda k:(-sum(frequencies[k]),k))
    return dict(platforms=[p for p,*_ in SPECS],n=denoms,dates=dates,
                counts={k:frequencies[k] for k in keys},
                fee_with={k:count("fee",k) for k in keys if k!="fee" and sum(count("fee",k))})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset",type=Path,default=Path("hub/dataset"))
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    data=calculate(args.dataset)
    output=json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n"
    if args.output:
        args.output.write_text(output,encoding="utf-8")
    else:
        print(output,end="")
