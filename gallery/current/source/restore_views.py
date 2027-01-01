"""Restore just the two frozen tables behind the ten derived views. No RPC or API key."""
import argparse, gzip, hashlib, json, shutil, tempfile, re, time
from pathlib import Path
from urllib.request import urlopen
BASE=Path(__file__).resolve().parent
URL='https://raw.githubusercontent.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/379fa57b7a29d1a69693ab3b8d17f3943933acb8/pilots/shilin_v2/'
def digest(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def good(path,rec):
    return path.is_file() and path.stat().st_size==rec['bytes'] and digest(path)==rec['sha256']
def run(dest,offline):
    specs=json.loads((BASE/'inputs/view-sources.json').read_text())
    locks=json.loads((BASE/'inputs/source-checksums.json').read_text())
    dest.mkdir(exist_ok=True,parents=True)
    for name,table in specs.items():
        target=dest/(name+'.csv')
        if table['sha256']!=locks[target.name]:raise ValueError('Source lock mismatch')
        if target.exists():
            if not good(target,table):raise ValueError('Existing file differs from frozen table. Use a new cache directory.')
            print(name,'cached and verified')
            continue
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            out=Path(tmp)/target.name
            with out.open('wb') as h:
                for k,part in enumerate(table['parts']):
                    path=part['path']
                    if not re.fullmatch(r'data/p3_v6/(registry|metadata_coverage)/part-\d+\.csv\.gz',path):raise ValueError('Unexpected source path')
                    local=dest/path
                    if not good(local,part):
                        if offline or local.exists():raise ValueError(f'Check cached shard {local}')
                        local.parent.mkdir(parents=True,exist_ok=True)
                        cached=Path(tmp)/local.name
                        for attempt in range(3):
                            try:
                                with urlopen(URL+path,timeout=120) as data,cached.open('wb') as w:
                                    shutil.copyfileobj(data,w)
                                if not good(cached,part):raise OSError('Shard checksum mismatch')
                                cached.replace(local)
                                break
                            except OSError:
                                if attempt==2:raise
                                time.sleep(2**attempt)
                    with gzip.open(local,'rb') as stream:
                        this=stream.read(table['header_bytes'])
                        if not k:header=this;h.write(header)
                        elif this!=header:raise ValueError('Header mismatch')
                        shutil.copyfileobj(stream,h)
            if not good(out,table):raise ValueError('Uncompressed table differs from source')
            out.replace(target)
        print(name,table['rows'],'verified',table['sha256'])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    p.add_argument('--offline',action='store_true',help='Only use cached shards under data/p3_v6')
    a=p.parse_args()
    run(a.destination,a.offline)

