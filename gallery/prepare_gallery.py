"""Extract the descriptive panels and the event example from the frozen tables."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

SOURCE_REVISION = "379fa57b7a29d1a69693ab3b8d17f3943933acb8"
PLATFORMS = {"pump.fun": "Pump.fun", "clanker": "Clanker", "four.meme": "Four.meme V2"}
DAYS = [f"2026-10-{i:02d}" for i in range(8, 15)]
RULE_MASTERS = [
    ("Pump.fun", "solana/layer4/mechanism-facts.csv", "fact"),
    ("Clanker", "base/layer4/mechanism-facts.csv", "fact"),
    ("Four.meme V2", "bsc/layer4/four_meme_mechanisms.csv", "statement"),
]
DIGEST = {
    "registry.csv": "e5670346c228529c65c9011f6b3882ccc5034684fff97483379dbc585329e020",
    "pm_mapping.csv": "4e3235e534d4cb158c57d33d8eae1d7a4f50858934f424f6e12ec93257b862c3",
    "solana/layer4/mechanism-facts.csv": "4bc284ec5f6034cc1bbc95ff07e69a2f1dfadda8276cd502edc67ff1b44af31e",
    "base/layer4/mechanism-facts.csv": "f7b0023abda40edbf30f10c9b2136cabc97a37e46ca9c595113ac3fde9e59d38",
    "bsc/layer4/four_meme_mechanisms.csv": "e2658c49786088cc22688d13ea8b390d6f2bd865edcb7e6b1f99a90f6affa622",
    "shared/layer5/bls_initial_release.csv": "473f881852bc1e61b34a99e9aaf377c7d91048ad461d6a4f35767cfe5c882be3",
    "base/layer3/news_facts.csv": "e295583cf0cb203615c514b71f8761e00e6c3625f6f77cdc1c20a115cb4a4bd8",
}
CHAIN_LABEL = {"solana:mainnet": "Solana", "eip155:8453": "Base", "eip155:56": "BNB Smart Chain"}
FEE_TERM = re.compile(r"\bfees?\b", re.IGNORECASE)


def rows(root, relative):
    path = root / relative
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != DIGEST[relative]:
        raise ValueError(f"Input does not match the frozen release: {path}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def prepare(core, ecosystem):
    counts = Counter()
    seen = set()
    for row in rows(core, "registry.csv"):
        if row["token_id"] in seen:
            raise ValueError("Duplicate token_id in frozen registry")
        seen.add(row["token_id"])
        counts[row["created_at_utc"][:10], row["platform_id"]] += 1

    if len(seen) != 367373 or set(counts) != {(d, p) for d in DAYS for p in PLATFORMS}:
        raise ValueError("Unexpected creation cohort")
    days = {d: {name: counts[d, key] for key, name in PLATFORMS.items()} for d in DAYS}

    rules = {}
    for platform, relative, field in RULE_MASTERS:
        texts = [row[field] for row in rows(ecosystem, relative)]
        if not all(text.strip() for text in texts):
            raise ValueError(f"Empty statement in {relative}")
        rules[platform] = {"mentions": sum(bool(FEE_TERM.search(t)) for t in texts),
                           "statements": len(texts)}

    targets = {"chain": "Chain", "platform": "Platform", "shared_economic_event": "Shared economy"}
    scoped = Counter()
    applicable = Counter()
    for row in rows(core, "pm_mapping.csv"):
        kind = targets[row["link_type"]]
        scoped[kind] += 1
        for chain in row["applicable_chain_keys"].split("|"):
            applicable[kind, CHAIN_LABEL[chain]] += 1
    network = {kind: {"mappings": scoped[kind], "applicable":
                      {label: applicable[kind, label] for label in CHAIN_LABEL.values()}}
               for kind in targets.values()}

    (notice,) = [r for r in rows(ecosystem, "base/layer3/news_facts.csv")
                 if r["record_id"] == "BASE-NEWS-007"]
    # Use the stated first notice in the record, not its later resolution timestamp.
    first = re.search(r"First notice (\d\d:\d\d:\d\d\.\d+)Z", notice["event_time_or_period"])
    if not first:
        raise ValueError("First-notice time is absent")
    event = {"record_id": notice["record_id"], "date": notice["publication_date"],
             "first_notice_utc": first[1] + "Z", "url": notice["primary_source_url"]}
    (cpi,) = [r for r in rows(ecosystem, "shared/layer5/bls_initial_release.csv")
              if r["series"] == "CUUR0000SA0" and r["observation_date"] == "2026-09-01"]
    cpi_release = {
        "series": cpi["series"], "reference_month": cpi["observation_date"][:7],
        "public_utc": cpi["release_embargo_end_utc"], "url": cpi["source_url"]
    }
    with Path(__file__).with_name("calendar_inputs.csv").open(encoding="utf-8", newline="") as f:
        calendar = {row["id"]: row for row in csv.DictReader(f)}
    plan = calendar["planned_ecosystem"]
    if plan["start_utc"] or plan["evidence_class"] != "planned" or plan["kind"] != "planned_target":
        raise ValueError("The future ecosystem endpoint has no frozen observations")
    if any(calendar[k]["evidence_class"] != "frozen" for k in ("cohort", "bridge", "cpi")):
        raise ValueError("Creation, bridge and CPI examples require frozen evidence")
    return days, {"source_revision": SOURCE_REVISION, "cpi_release": cpi_release,
            "fee_mentions": rules, "contextual_mappings": network, "event_example": event}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--core", type=Path, required=True, help="Directory with registry.csv and pm_mapping.csv")
    cli.add_argument("--ecosystem", type=Path, required=True, help="Directory containing solana/, base/ and bsc/")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--daily", type=Path, required=True, help="Output CSV of 21 platform-day counts")
    args = cli.parse_args()
    days, output = prepare(args.core, args.ecosystem)
    with args.daily.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["date_utc", "platform", "creations"])
        for date, counts in days.items():
            for platform, count in counts.items():
                writer.writerow([date, platform, count])
    args.out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
