"""As-of contextual joins for the 379fa57b edition. Python 3.12, no network.

python3 link_context.py /authorised/core-or-ZIP --summary context_counts.json
Use --aggregate-dir DIR for the three public coverage CSVs.
Append --private-dir /local/new_directory only for authorised local analysis.
The private output contains sensitive identifiers and restricted price records.
Never distribute these files. The summary contains counts only.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from contextlib import ExitStack
import argparse, csv, hashlib, io, json, os, random, zipfile

DIGESTS = {
 "registry":"e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020",
 "pm_mapping":"4e3235e534d4cb158c57d33d8eae1d7a4f50858934f424f6e12ec93257b862c3",
 "pm_markets":"8dc290b32516840442ab46e1ab737e4f40694b06c69d1ea931bf9663ea96c2e1",
 "pm_prices":"145dc042cd7f77f9e2fde8f94e6e646bd90c959b16f69641f974a8d35690e0a1",
 "pm_outcomes":"4dc907ea5a8801072e28d0f421db1bfe73dfc30eb448fe46f4fa7a9a1f778091"}
PLATFORMS = {"solana:mainnet":"pump.fun","eip155:8453":"clanker","eip155:56":"four.meme"}
EVENTS = {"bridge":("2026-10-09T13:48:00Z",1440),"cpi":("2026-10-14T12:30:00Z",600)}
AGE = 86400

def require(value, message):
    if not value:
        raise ValueError(message)

def seconds(t):
    v=datetime.fromisoformat(t)
    require(v.tzinfo is not None, "Naive timestamp")
    return v.timestamp()

def utc(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat().replace("+00:00","Z")

class HashedReader(io.RawIOBase):
    def __init__(self, stream):
        self.stream=stream
        self.digest=hashlib.sha256()
    def readable(self):
        return True
    def readinto(self, dst):
        n=self.stream.readinto(dst)
        self.digest.update(memoryview(dst)[:n])
        return n

def table(root, name):
    # Stream only expected members. No archive extraction or symlink traversal.
    with ExitStack() as stack:
        if root.is_dir():
            folder=root/"core" if (root/"core").is_dir() else root
            path=folder/(name+".csv")
            if name=="registry" and not path.exists():
                path=folder/"creation_events.csv"
            f=stack.enter_context(path.open("rb"))
        else:
            z=stack.enter_context(zipfile.ZipFile(root))
            options=["core/"+name+".csv",name+".csv"]
            if name=="registry":
                options+=["core/creation_events.csv","creation_events.csv"]
            member=next(v for v in options if v in z.namelist())
            f=stack.enter_context(z.open(member))
        reader=HashedReader(f)
        source=stack.enter_context(io.TextIOWrapper(io.BufferedReader(reader,1024**2),encoding="utf-8-sig",newline=""))
        yield from csv.DictReader(source)
        require(reader.digest.hexdigest()==DIGESTS[name],"Unexpected 379fa57b input: "+name)

def series(root):
    markets={r["pm_market_key"]:r for r in table(root,"pm_markets")}
    outcomes={r["pm_outcome_key"]:r for r in table(root,"pm_outcomes")}
    maps=list(table(root,"pm_mapping"))
    require(len(maps)==28 and len({m["pm_outcome_key"] for m in maps})==28, "Unexpected outcomes")
    selected={(r["pm_outcome_key"],r["history_resolution_seconds"]):[] for r in maps}
    for p in table(root,"pm_prices"):
        key=p["pm_outcome_key"],p["resolution_seconds"]
        if key not in selected or p["eligible_for_asof"].lower()!="true":
            continue
        if int(key[1])<=0 or p["is_settlement_point"].lower()=="true" or not (0<=float(p["price"])<=1):
            continue
        end=seconds(p["effective_information_time_utc"])
        require(end==seconds(p["bucket_start_utc"])+int(key[1]),"Bucket timing mismatch")
        selected[key].append((end,p["price_observation_id"],p["price"]))
    bychain=defaultdict(list)
    for j,m in enumerate(sorted(maps,key=lambda r:r["mapping_id"]),1):
        market=markets[m["pm_market_key"]]
        outcome=outcomes[m["pm_outcome_key"]]
        require(outcome["pm_market_key"]==m["pm_market_key"] and outcome["outcome_label"]=="Yes","Bad outcome")
        start=max(seconds(t) for t in [m["semantic_valid_from_utc"],market["opened_at_utc"]] if t)
        stop=min(seconds(t) for t in [m["semantic_valid_to_utc"],market["scheduled_close_at_utc"],market["actual_close_at_utc"],market["resolved_at_utc"]] if t)
        points=sorted(selected[m["pm_outcome_key"],m["history_resolution_seconds"]])
        ends=[p[0] for p in points]
        require(len(ends)==len(set(ends))>0,"Empty or nonunique series")
        for chain in m["applicable_chain_keys"].split("|"):
            if m["link_type"]=="platform":
                require(m["target_id"]==PLATFORMS[chain],"Wrong platform")
            bychain[chain].append((f"S{j:02d}",m,start,stop,ends,points))
    require(sum(map(len,bychain.values()))==38,"Unexpected scope")
    return bychain

def launches(root):
    tokens=defaultdict(list)
    lookup={}
    for r in table(root,"registry"):
        chain=r["chain_key"]
        t=r["created_at_utc"]
        token=r["token_id"]
        require(r["platform_id"]==PLATFORMS[chain] and r["execution_status"]=="success_committed","Creation mismatch")
        tokens[chain,t[:10]].append(token)
        lookup[token]=seconds(t)
    require(len(lookup)==sum(map(len,tokens.values()))==367373 and len(tokens)==21,"Registry mismatch")
    all_rows=defaultdict(list)
    sample=defaultdict(list)
    rng=random.Random(20261231)
    n=0
    for (chain,d),ids in sorted(tokens.items()):
        all_rows[chain].extend((lookup[v],v,"","") for v in ids)
        for v in rng.sample(sorted(ids),10):
            n+=1
            sample[chain].append((lookup[v],v,f"P{n:03d}",""))
    return all_rows,sample

def match(product, anchors, maps, private):
    sums=defaultdict(Counter)
    totals=Counter()
    result={"anchors":sum(map(len,anchors.values())),"by_scope":{},"by_platform":{},"by_series":{}}
    with ExitStack() as files:
        writer=None
        if private:
            stream=files.enter_context((private/(product+".csv")).open("x",encoding="utf-8",newline=""))
            writer=csv.writer(stream)
            writer.writerow(["platform","chain_key","anchor_utc","token_id","sample_id","event","relative_minute","series","scope","mapping_id","pm_outcome_key","status","observation_id","bucket_end_utc","price"])
        for chain,items in anchors.items():
            times=[t for t,*_ in items]
            for label,m,start,stop,ends,points in maps[chain]:
                scope=m["link_type"]
                eligible=outside=0
                for k,t in enumerate(times):
                    idx=-1
                    if not (start<=t<stop):
                        outside+=1
                        status="outside_validity"
                    else:
                        idx=bisect_left(ends,t)-1
                        if idx>=0 and t-ends[idx]<=AGE:
                            eligible+=1
                            status="eligible"
                        else:
                            status="no_prior_price"
                    if writer:
                        _,token,sample,event=items[k]
                        quote=points[idx] if status=="eligible" else None
                        writer.writerow([PLATFORMS[chain],chain,utc(t),token,sample,*((event[0],event[1]) if event else ("","")),label,scope,m["mapping_id"],m["pm_outcome_key"],status,quote[1] if quote else "",utc(quote[0]) if quote else "",quote[2] if quote else ""])
                cell=dict(candidate=len(items),eligible=eligible,outside_validity=outside,no_prior_price=len(items)-outside-eligible)
                totals.update(cell)
                for key,group in (("by_scope",scope),("by_platform",PLATFORMS[chain]),("by_series",label)):
                    sums[key,group].update(cell)
    for (key,group),counter in sorted(sums.items()):
        result[key][group]=dict(counter)
    result.update(totals)
    return result

def aggregate(folder, groups, maps, summary):
    folder.mkdir(parents=True,exist_ok=True)
    chains={"solana:mainnet":"solana","eip155:8453":"base","eip155:56":"bsc"}
    for part,anchors in groups.items():
        kind={"hours":"platform_hour","minutes":"event_minute","sample":"sample_launch"}[part]
        head={"hours":["hour_utc"],"minutes":["event","minute","anchor_utc"],"sample":["n"]}[part]
        rows=[]
        for chain,values in anchors.items():
            expected=len(maps[chain])
            prefix=[chains[chain],PLATFORMS[chain]]
            if part=="sample":
                cells=summary[kind]["by_platform"][PLATFORMS[chain]]
                rows.append(prefix+[len(values),cells["candidate"],cells["eligible"]])
                continue
            for t,_,_,event in values:
                valid=0
                for _,_,start,stop,ends,_ in maps[chain]:
                    k=bisect_left(ends,t)-1
                    if start<=t<stop and k>=0 and t-ends[k]<=AGE:
                        valid+=1
                rows.append(prefix+([*event] if event else [])+[utc(t),expected,valid])
        require(sum(r[-1] for r in rows)==summary[kind]["eligible"],"Eligibility mismatch")
        require(sum(r[-2] for r in rows)==summary[kind]["candidate"],"Candidate mismatch")
        with (folder/("context_"+part+".csv")).open("w",encoding="utf-8",newline="") as stream:
            writer=csv.writer(stream)
            writer.writerow(["chain","platform",*head,"expected","valid"])
            writer.writerows(rows)


def run(root, private=None, aggregate_dir=None):
    if private:
        private=private.resolve()
        # Keep identifiers and third-party records away from the publication tree.
        for parent in (private,*private.parents):
            require(not (parent/".git").exists() and not (parent/"hub/publish-manifest.json").exists(),"Private output must be outside repositories")
        private.mkdir(parents=True,exist_ok=False,mode=0o700)
    maps=series(root)
    all_rows,sample=launches(root)
    first=seconds("2026-10-08T00:00:00Z")
    hours={c:[(first+h*3600,"","","") for h in range(168)] for c in PLATFORMS}
    minutes={c:[(seconds(ts)+m*60,"","",(event,m)) for event,(ts,n) in EVENTS.items() for m in range(-n,n)] for c in PLATFORMS}
    summary={"revision":"379fa57b","age_limit_hours":24,
             "clock":"latest completed bucket strictly before anchor, start inclusive and stop exclusive",
             "scope":"Retrospective contextual matches. Historical rule versions are unverified. No mapped outcome directly covers the CPI release or the Base bridge notice.",
             "mapping_count":28,"platform_outcome_links":38,
             "series":{label:dict(scope=m["link_type"],seconds=int(m["history_resolution_seconds"])) for entries in maps.values() for label,m,*_ in entries}}
    for label,group in [("sample_launch",sample),("platform_hour",hours),("event_minute",minutes),("all_launch",all_rows)]:
        summary[label]=match(label,group,maps,private)
    for event in EVENTS:
        group={c:[v for v in items if v[-1][0]==event] for c,items in minutes.items()}
        summary[event]=match(event,group,maps,None)
    require(summary["all_launch"]["eligible"]==5856212,"Launch reconciliation failed")
    if aggregate_dir:
        aggregate(aggregate_dir,{"hours":hours,"minutes":minutes,"sample":sample},maps,summary)
    return summary

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("source",type=Path,help="Authorised archive or core directory")
    a.add_argument("--summary",type=Path)
    a.add_argument("--aggregate-dir",type=Path,help="Public aggregate clocks with no private keys or prices")
    a.add_argument("--private-dir",type=Path,help="Optional new directory outside repositories. Contains restricted joins.")
    p=a.parse_args()
    os.umask(0o077)
    obj=run(p.source,p.private_dir,p.aggregate_dir)
    text=json.dumps(obj,sort_keys=True,separators=(",",":"))+"\n"
    if p.summary:
        p.summary.write_text(text,encoding="utf-8")
    else:
        print(text,end="")
