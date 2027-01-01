"""Generate the study catalogue, data card and metadata for the review package."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLUG = "Web3AI4IO-SD-replication"
GH = "https://github.com/sunshineluyao/" + SLUG
SOURCE = "https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8"
REPLICATION = GH + "/tree/e82adf2c622ea1308e0b1fda70f44da5e839d88d"
MANUSCRIPT = "https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/21c1f33dd18b15df22b2139ca3651f330f429705"
TITLE = "A five-layer data resource for token launches across three blockchain ecosystems"

CONTEXT = {
    "@language": "en",
    "@vocab": "https://schema.org/",
    "citeAs": "cr:citeAs",
    "column": "cr:column",
    "conformsTo": "dct:conformsTo",
    "cr": "http://mlcommons.org/croissant/",
    "rai": "http://mlcommons.org/croissant/RAI/",
    "data": {
        "@id": "cr:data",
        "@type": "@json"
    },
    "dataType": {
        "@id": "cr:dataType",
        "@type": "@vocab"
    },
    "dct": "http://purl.org/dc/terms/",
    "equivalentProperty": "cr:equivalentProperty",
    "examples": {
        "@id": "cr:examples",
        "@type": "@json"
    },
    "extract": "cr:extract",
    "field": "cr:field",
    "fileProperty": "cr:fileProperty",
    "fileObject": "cr:fileObject",
    "fileSet": "cr:fileSet",
    "format": "cr:format",
    "includes": "cr:includes",
    "isLiveDataset": "cr:isLiveDataset",
    "jsonPath": "cr:jsonPath",
    "key": "cr:key",
    "md5": "cr:md5",
    "parentField": "cr:parentField",
    "path": "cr:path",
    "recordSet": "cr:recordSet",
    "references": "cr:references",
    "regex": "cr:regex",
    "repeated": "cr:repeated",
    "replace": "cr:replace",
    "samplingRate": "cr:samplingRate",
    "sc": "https://schema.org/",
    "separator": "cr:separator",
    "source": "cr:source",
    "subField": "cr:subField",
    "transform": "cr:transform",
    "prov": "http://www.w3.org/ns/prov#"
}

CATALOGUE_COLUMNS = {
    "component": "Core or ecosystem portion of the frozen study.",
    "path": "Table path in the study inventory. Only admitted files have a payload path.",
    "layer": "Study layer number or auxiliary prediction-market linkage.",
    "record_unit": "Meaning of one row.", "primary_key": "Ordered key column names, serialized as a JSON array.",
    "source_rows": "Rows in the source study table, including out-of-package tables.",
    "canonical_sha256": "SHA-256 of the uncompressed canonical study CSV.",
    "decision": "Reviewed policy: direct, derived_only or code_only.",
    "allow_canonical_csv": "Whether the exact frozen CSV may be included.",
    "package_path": "CSV path in this package. Empty for catalogue-only tables.",
    "alias_of": "Name of the canonical record population represented under another filename, when applicable."
}
FIELD_COLUMNS = {
    "component": "Study component.", "path": "Canonical study table path.",
    "field": "Column heading exactly as stored.", "reader_type": "Type used by the CSV reader profile.",
    "description": "Meaning or source definition of the field.", "key_part": "Membership in the row identifier.",
    "missing_value": "How to interpret empty fields, including the relevant coverage or state records.",
    "interpretive_type": "Scientific interpretation of a stored value, including date or flag encodings.",
    "dictionary_evidence": "Frozen source of the variable definitions.",
    "scope_evidence": "Frozen source of the table scope.",
    "frequency": "Native sampling, event or documentary cadence of the table.",
    "unit": "Physical, economic or representational unit at the stated row scope.",
    "field_clock": "Meaning of the field's time or the clock of its parent table.",
    "sample_scope": "Observed population or covered calendar interval of the source table.",
    "range_kind": "Whether the value domain is measured, defined by design, or left unasserted.",
    "value_domain": "Range or constraint with its source qualification.",
    "example": "A representative observation, published aggregate, or illustrative format.",
    "example_status": "How the example was obtained and whether it is a measurement."
}

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def resource(root, relative, ident, description, fields, keys):
    path = root / relative
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    file_id = "files/" + ident
    file = {"@type":"cr:FileObject", "@id":file_id, "name":relative, "description":description,
            "encodingFormat":"text/csv", "contentUrl":relative, "sha256":digest}
    field_ids = {name:f"{ident}/{slug(name)}" for name, _, _ in fields}
    if len(set(field_ids.values())) != len(fields):
        raise ValueError(f"Field ID collision in {relative}")
    attrs = [{"@type":"cr:Field", "@id":field_ids[name], "name":name, "description":desc,
              "dataType":"sc:"+dtype,
              "source":{"fileObject":{"@id":file_id},"extract":{"column":name}}}
             for name, dtype, desc in fields]
    record = {"@type":"cr:RecordSet", "@id":ident, "name":ident, "description":description,
              "key":[{"@id":field_ids[k]} for k in keys], "field":attrs}
    return file, record


def generate(out):
    schema = json.loads((HERE/"table_schema.json").read_text())
    with (HERE/"rights_manifest.csv").open(newline="", encoding="utf-8-sig") as handle:
        rights = {(r["component"],r["path"]):r for r in csv.DictReader(handle)}
    with (HERE/"table_manifest.csv").open(newline="", encoding="utf-8-sig") as handle:
        manifest = {(r["component"],r["path"]):r for r in csv.DictReader(handle)}
    if len(schema)!=42 or set(rights)!=set(manifest) or {(t["component"],t["path"]) for t in schema}!=set(rights):
        raise ValueError("The schema, rights ledger and inventory must describe the same 42 tables")
    meta = out/"metadata"
    meta.mkdir(parents=True, exist_ok=True)
    with (HERE / "variable_dictionary.csv").open(encoding="utf-8", newline="") as handle:
        guide = list(csv.DictReader(handle))
    profile = {(r["component"], r["table"], r["field"]): r for r in guide}
    declared = {(t["component"], t["path"], name) for t in schema for name, _, _ in t["fields"]}
    if len(guide) != len(declared) or set(profile) != declared:
        raise ValueError("The variable dictionary must cover every declared field exactly once")
    extra = ("interpretive_type", "dictionary_evidence", "scope_evidence", "frequency", "unit", "field_clock", "sample_scope", "range_kind", "value_domain", "example", "example_status")
    cat, field_rows, items, configs = [], [], [], []
    for t in schema:
        c, path = t["component"], t["path"]
        row=rights[c,path]
        admitted=row["allow_canonical_csv"]=="yes"
        rel=f"data/{c}/{path}" if admitted else ""
        cat.append(dict(component=c, path=path, layer=t["layer"], record_unit=t["unit"],
                        primary_key=json.dumps(t["key"],separators=(",",":")), source_rows=t["source_rows"],
                        canonical_sha256=manifest[c,path]["canonical_sha256"], decision=row["decision"],
                        allow_canonical_csv=row["allow_canonical_csv"], package_path=rel, alias_of=manifest[c,path]["alias_of"]))
        for name, typ, desc in t["fields"]:
            entry = profile[c,path,name]
            field_rows.append(dict(component=c,path=path,field=name,reader_type=typ,description=entry["definition"],
                                   key_part="yes" if name in t["key"] else "no",missing_value=entry["missing"],
                                   **{k:entry[k] for k in extra}))
        if admitted:
            ident=slug(c+"-"+path.removesuffix(".csv"))
            distribution,record=resource(out,rel,ident,t["unit"],t["fields"],t["key"])
            distribution["creditText"]=row["attribution"]
            distribution["conditionsOfAccess"]=row["release_conditions"]
            distribution["license"]={"@type":"sc:CreativeWork","name":row["license_or_basis"]}
            if path.startswith("solana/layer4/mechanism-facts-window-"):
                master = "ecosystem-solana-layer4-mechanism-facts/record-id"
                id_field = next(f for f in record["field"] if f["name"] == "record_id")
                id_field["references"] = {"field": {"@id": master}}
            items.append((distribution,record))
            configs.append((ident,rel))
    write_csv(meta/"table_catalogue.csv",CATALOGUE_COLUMNS,cat)
    write_csv(meta/"fields.csv",FIELD_COLUMNS,field_rows)
    for name,rel,cols,keys,description in [
        ("table-catalogue","metadata/table_catalogue.csv",CATALOGUE_COLUMNS,["component","path"],"One governance and schema entry per study table."),
        ("field-catalogue","metadata/fields.csv",FIELD_COLUMNS,["component","path","field"],"One field definition per column per study table.")]:
        fields=[(k,"Integer" if k=="source_rows" else "Text",v) for k,v in cols.items()]
        items.append(resource(out,rel,name,description,fields,keys))
    rai=json.loads((HERE/"rai.json").read_text())
    lineage={"prov:wasDerivedFrom":[{"@id":SOURCE}],"prov:wasGeneratedBy":[{"@id":REPLICATION}]}
    provenance=dict(rai, **lineage)
    write_json(out/"rai_metadata.json",{"@context":CONTEXT,"@type":"sc:Dataset","@id":"catalogue-edition",**provenance})
    desc=f"Governance-reviewed distribution of {len(configs)} admitted study tables, with a catalogue of all 42 study tables and {len(field_rows)} column definitions. The publication date refers to the January 2027 GitHub catalogue edition. The package is an offline review candidate with no HF publication date."
    doc={"@context":CONTEXT,"@type":"sc:Dataset","@id":"catalogue-edition",
        "conformsTo":["http://mlcommons.org/croissant/1.1","http://mlcommons.org/croissant/RAI/1.0"],
        "name":TITLE,"description":desc,"url":GH,"license":GH+"/blob/main/release/rights_manifest.csv",
        "dateCreated":"2027-01-01","datePublished":"2027-01-01","version":"1.0.0-rc.2",
        "creator":[{"@type":"sc:Person","name":n} for n in ["Shilin Ou","Yutian Wang","Luyao Zhang","Xuewen Yu","Lingfang Li","Lin William Cong"]],
        "citeAs":TITLE+". Study source 379fa57b. Use the component terms and source attributions in metadata/rights_manifest.csv.",
        "keywords":["token issuance","market formation","research data governance"],
        "distribution":[a for a,b in items],"recordSet":[b for a,b in items],**provenance}
    write_json(out/"croissant.json",doc)
    configs_front=[("table-catalogue","metadata/table_catalogue.csv"),("field-catalogue","metadata/fields.csv"),*configs]
    config_lines=[]
    for ident,rel in configs_front:
        config_lines.extend([f"- config_name: {ident}"]+(["  default: true"] if ident=="table-catalogue" else [])+
                            ["  data_files:", "  - split: inventory" if rel.startswith("metadata/") else "  - split: observations",f"    path: {rel}"])
    card=(HERE/"dataset_card.md").read_text().replace("{{CONFIGS}}","\n".join(config_lines)).replace("{{N}}",str(len(configs))).replace("{{WITHHELD}}",str(42-len(configs))).replace("{{FIELDS}}",str(len(field_rows))).replace("{{REVISION}}",SOURCE)
    (out/"README.md").write_text(card,encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="Package root containing the admitted canonical CSV files")
    generate(parser.parse_args().out)
