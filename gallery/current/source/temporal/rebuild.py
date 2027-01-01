"""Recompute the network evidence locally from the verified registry. No network requests."""
from pathlib import Path
import argparse, csv, json, subprocess, tempfile, os, shutil
from analysis import compute
from load_data import ingest
from normalise import compute as verify_reference, drawfile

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
        for minutes in (30,60,120):
            for method in ('week','within'):
                with (tmp/drawfile(method,minutes)).open('w') as f:
                    subprocess.run([str(tmp/'swap'),str(cache),method,str(minutes)],stdout=f,check=True)
        results=verify_reference(tmp)
        for r in results:
            if r['steps_per_edge']==20:
                print(r['platform'],r['minutes'],r['shuffle'],'ratio',round(r['ratio'],3))
        for name in ['sample.json']+[drawfile(m,v) for v in (30,60,120) for m in ('week','within')]:
            shutil.copyfile(tmp/name,HERE/name)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registry',type=Path)
    parser.add_argument('derived',type=Path)
    args=parser.parse_args()
    run(args.registry,args.derived)
