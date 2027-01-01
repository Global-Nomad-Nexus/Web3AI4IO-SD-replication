"""Check Croissant, RAI and card mappings against the real reviewed CSVs."""
import argparse
from collections import Counter
import csv
import hashlib
from importlib.metadata import version
import json
from pathlib import Path

import mlcroissant as mc
import yaml
from rdflib import Graph, URIRef

CROISSANT="http://mlcommons.org/croissant/"
REQUIRED_RAI=("dataLimitations","dataBiases","personalSensitiveInformation","dataUseCases","dataSocialImpact","hasSyntheticData")


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as source:
        return list(csv.DictReader(source))


def require(test, message):
    if not test:
        raise ValueError(message)


def check_csv(path, fields, key, count):
    with path.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        require(reader.fieldnames==fields, f"Column order mismatch: {path}")
        seen=set()
        first=None
        for row in reader:
            if first is None: first=row
            pk=tuple(row[k] for k in key)
            require(all(pk) and pk not in seen, f"Missing/duplicate row key in {path}: {key}")
            seen.add(pk)
        require(len(seen)==count, f"Row count mismatch: {path}")
        return first


def validate(package):
    candidate=json.loads((package/"croissant.json").read_text())
    rai=json.loads((package/"rai_metadata.json").read_text())
    required=["rai:"+v for v in REQUIRED_RAI]+["prov:wasGeneratedBy","prov:wasDerivedFrom"]
    require(all(k in rai and rai[k]==candidate[k] for k in required),"RAI/provenance mismatch")
    require(rai['rai:hasSyntheticData'] is False,"Observation package contains empirical data")
    require(all(v==candidate[k] for k,v in rai.items() if k.startswith(('rai:','prov:'))),"RAI sidecar differs from Croissant")
    graph=Graph().parse(data=json.dumps(candidate),format="json-ld")
    require(any(graph.triples((None,URIRef("http://purl.org/dc/terms/conformsTo"),None))),"Missing JSON-LD conformance statement")
    card_text=(package/"README.md").read_text()
    card=yaml.safe_load(card_text.split('---\n',2)[1])
    records={r['@id']:r for r in candidate['recordSet']}
    files={f['@id']:f for f in candidate['distribution']}
    require(len(records)==len(candidate['recordSet']) and len(files)==len(candidate['distribution']),"Duplicate Croissant ID")
    cfg_names=[c['config_name'] for c in card['configs']]
    require(len(cfg_names)==len(set(cfg_names)) and set(cfg_names)==set(records),"Card/Croissant config mismatch")
    cats=read_csv(package/'metadata/table_catalogue.csv')
    defs=read_csv(package/'metadata/fields.csv')
    rights=read_csv(package/'metadata/rights_manifest.csv')
    require(len(cats)==42 and Counter(r['component'] for r in cats)=={'core':15,'ecosystem':27},"Missing study tables")
    identify=lambda r:(r['component'],r['path'])
    rights_by_key={identify(r):r for r in rights}
    require(len(rights)==len(rights_by_key)==42 and set(rights_by_key)==set(map(identify,cats)),"Rights register not exhaustive")
    for r in cats:
        rights_row=rights_by_key[identify(r)]
        require(all(r[k]==rights_row[k] for k in ('decision','canonical_sha256','allow_canonical_csv')),f"Governance mismatch in {r['path']}")
    allowed={r['package_path']:r for r in cats if r['allow_canonical_csv']=='yes'}
    require(all(not r['package_path'] for r in cats if r['allow_canonical_csv']=='no'),"Excluded table has a distribution URL")
    require(len(defs)==511,"Field catalogue must cover the fixed 511 columns")
    expected=set(allowed)|{'metadata/fields.csv','metadata/table_catalogue.csv'}
    require({f['contentUrl'] for f in files.values()}==expected,"Distribution/allowlist mismatch")
    data_files={p.relative_to(package).as_posix() for p in (package/'data').rglob('*') if p.is_file()}
    require(data_files==set(allowed),"Undeclared or missing observation payload")
    mapping={fid:package/f['contentUrl'] for fid,f in files.items()}
    dataset=mc.Dataset(package/'croissant.json',mapping=mapping)
    issues=dataset.metadata.ctx.issues
    require(not issues.errors and not issues.warnings,issues.report())
    read_sets=0
    for cfg in card['configs']:
        ident=cfg['config_name']
        rec=records[ident]
        rel=cfg['data_files'][0]['path']
        path=package/rel
        fields=rec['field']
        field_ids={f['@id']:f['name'] for f in fields}
        key=[field_ids[k['@id']] for k in rec['key']]
        fid=fields[0]['source']['fileObject']['@id']
        require(files[fid]['contentUrl']==rel and all(f['source']['fileObject']['@id']==fid and f['source']['extract']['column']==f['name'] for f in fields),f"Field/source mismatch: {ident}")
        with path.open('rb') as f:
            require(files[fid]['sha256']==hashlib.file_digest(f,'sha256').hexdigest(),f"Checksum mismatch: {ident}")
        count=(int(allowed[rel]['source_rows']) if rel in allowed else len(cats) if ident=='table-catalogue' else len(defs))
        first=check_csv(path,[f['name'] for f in fields],key,count)
        if first is None: continue
        observed=next(iter(dataset.records(ident)))
        require(set(observed)==set(field_ids),f"Official reader field mismatch: {ident}")
        for k in rec['key']:
            out=observed[k['@id']]
            value=out.decode() if isinstance(out,bytes) else str(out)
            require(value==first[field_ids[k['@id']]],f"Official reader key comparison failed: {ident} {k}")
        read_sets+=1
    catalogue = {(r["component"], r["path"]): r for r in cats}
    registry = catalogue["core", "registry.csv"]
    event_alias = catalogue["core", "creation_events.csv"]
    require(registry["canonical_sha256"] == event_alias["canonical_sha256"] and
            registry["source_rows"] == event_alias["source_rows"] == "367373",
            "The two creation views must refer to the same launch denominator")
    eco = package/"data/ecosystem"
    source_rules = {r["record_id"] for r in read_csv(eco/"solana/layer4/mechanism-facts.csv")}
    for window in ("l2", "l3"):
        subset = read_csv(eco/f"solana/layer4/mechanism-facts-window-{window}.csv")
        require(all(r["record_id"] in source_rules for r in subset),"A selected rule lacks a master record")
    def block_keys(filename):
        return {(r["hour_start_utc"], r["slot"]) for r in read_csv(eco/"solana/layer2"/filename)}
    require(block_keys("rpc_hourly_sample_selection.csv") == block_keys("rpc_transaction_count_sample_blocks.csv"),
            "A sampled block lacks a corresponding measurement or selection record")
    cpi = [r for r in read_csv(eco/"shared/layer5/bls_initial_release.csv")
           if r["series"] == "CUUR0000SA0" and r["observation_date"] == "2026-09-01"]
    require(len(cpi) == 1 and cpi[0]["release_embargo_end_utc"] == "2026-10-14T12:30:00+00:00",
            "The September CPI reference month must retain its October release time")
    return {"official_reader":"mlcroissant "+version("mlcroissant"),"validation_errors":0,"validation_warnings":0,
            "source_tables":len(cats),"field_definitions":len(defs),"approved_data_files":len(allowed),
            "excluded_tables":42-len(allowed),"croissant_recordsets":len(records),"official_sample_reads":read_sets,
            "source_rows_staged":sum(int(t['source_rows']) for t in allowed.values())}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package',type=Path,required=True)
    print(json.dumps(validate(parser.parse_args().package.resolve()),indent=2))
