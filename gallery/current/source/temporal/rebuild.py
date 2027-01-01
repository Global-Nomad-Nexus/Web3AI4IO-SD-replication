"""Recompute the network evidence locally from the verified registry. No network requests."""
from pathlib import Path
import argparse, csv, json, subprocess, tempfile, os, shutil
from analysis import compute
from load_data import ingest

HERE=Path(__file__).resolve().parent
def run(registry,derived):
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        cache=tmp/'minutes.csv'
        ingest(registry,cache)
        compute(cache,derived,tmp/'sample.json')
        rows=json.loads((tmp/'sample.json').read_text())
        compiler=shutil.which('g++')
        if not compiler:
            raise RuntimeError('A C++17 compiler with OpenMP is needed to repeat both swap experiments.')
        subprocess.run([compiler,'-O3','-fopenmp','-std=c++17',str(HERE/'swap.cpp'),'-o',str(tmp/'swap')],check=True)
        for filename,extra in [('rewired.csv',[]),('within.csv',['within'])]:
            with (tmp/filename).open('w') as f:
                subprocess.run([str(tmp/'swap'),str(cache)]+extra,stdout=f,check=True)
            with (tmp/filename).open() as f:
                records=list(csv.DictReader(f))
            for i,row in enumerate(rows):
                results=[v for v in records if int(v['platform'])==i]
                ref=next(v for v in results if v['replicate']=='0')
                hourly=next(v for v in row['sensitivity'] if v['minutes']==60)
                assert int(ref['k'])==hourly['k'] and int(ref['core_addresses'])==hourly['addresses']
                for checkpoint in (5,20):
                    assert sorted(int(v['replicate']) for v in results if int(v['proposals_per_edge'])==checkpoint)==list(range(1,100))
                print(filename,row['name'],hourly['addresses'],'addresses at k =',hourly['k'])
        for name in ('sample.json','rewired.csv','within.csv'):
            shutil.copyfile(tmp/name,HERE/name)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registry',type=Path)
    parser.add_argument('derived',type=Path)
    args=parser.parse_args()
    run(args.registry,args.derived)
