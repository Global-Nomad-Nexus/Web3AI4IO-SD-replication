"""Aggregate a documented-fee stress test on a private Four.meme pilot.

python3 fee_basket.py --evidence /private/pilot/outputs --dataset /path/to/hub/dataset

Standard library, offline only. Emits aggregate counts and rounded basket
totals. Do not distribute private event rows, venue identifiers or times.
"""
import argparse
import csv
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path

NATIVE = "0x" + "0" * 40
UNIT = 10**18
QMIN = UNIT // 100
GUIDE = UNIT // 1000
REVISED = QMIN // 50
RULE_FILE = "bsc/layer4/four_meme_mechanisms.csv"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def compute(evidence, dataset):
    rule_path = dataset / "data/ecosystem" / RULE_FILE
    [rights] = [r for r in read(dataset / "metadata/rights_manifest.csv")
                if r["path"] == RULE_FILE and r["allow_canonical_csv"] == "yes"]
    raw = rule_path.read_bytes().replace(b"\r\n", b"\n")
    check(any(sha256(v).hexdigest() == rights["canonical_sha256"]
              for v in [raw, raw.replace(b"\n", b"\r\n")]), "Recheck the L4 source.")
    rules = {r["fact_id"]: r for r in read(rule_path)}
    check("one-percent platform trading fee with a stated minimum of 0.001 BNB"
          in rules["F05"]["statement"] and rules["F05"]["source_id"] == "FM01"
          and rules["F22"]["source_id"] == "FM09", "Recheck F05 and F22.")
    panel = [r for r in read(evidence / "token_age_trade.csv") if r["platform"] == "four.meme"]
    states = read(evidence / "bsc_point_states.csv")
    events = [r for r in read(evidence / "trade_evidence.csv") if r["platform"] == "four.meme"]
    ids = {r["sample_id"] for r in panel}
    check(len(ids) == 70 and len(panel) == 210 and all(
        r["network"] == "eip155:56" and r["event_count_scope"] == "complete" for r in panel),
        "Incomplete or changed token-age sample.")
    check(len(events) == len({r["tx"] for r in events}) == 71 and all(
        r["sample_id"] in ids and r["venue"] == "launch" and r["side"] in ("buy", "sell")
        and 0 <= int(r["age_s"]) < 72*3600 and min(int(r[k]) for k in ("quote_raw","token_raw")) > 0
        for r in events), "Review the venue-level event definition.")
    check(len(states) == 280 and {(s["sample_id"],int(s["hours"])) for s in states}
          == {(i,h) for i in ids for h in (0,24,48,72)}, "Missing checkpoints.")
    check(all(s["liquidity_added"] == "0" for s in states), "Check migration coverage.")
    # The creation checkpoint uses the end of the creation block. It can
    # include other transactions in that block. Follow-up endpoints are the
    # last block strictly before the age boundary, not wall-clock samples.
    native = [e for e in events if e["quote_id"].lower() == NATIVE]
    checkpoints = [s for s in states if s["quote_id"].lower() == NATIVE]
    nids = {s["sample_id"] for s in checkpoints}
    check(len(checkpoints) == 4*len(nids) and
          {e["sample_id"] for e in native} == nids and
          all((e["sample_id"] in nids) == (e["quote_id"].lower() == NATIVE) for e in events),
          "Mixed or changed quote asset.")
    for state in checkpoints:
        signed = sum((1 if e["side"] == "buy" else -1) * int(e["quote_raw"]) for e in native
                     if e["sample_id"] == state["sample_id"]
                     and int(e["block_or_slot"]) <= int(state["block"]))
        check(signed == int(state["funds_raw"]), "Manager funds fail reconciliation.")
    check(all(int(e["fee_raw"]) == int(e["quote_raw"])//100 for e in native),
          "Base-fee diagnostic changed. Review charge definitions.")
    # Use the manager's positive quote leg (native BNB, 18 decimals) as the
    # fee basis. This does not measure the trader's total cost or sale proceeds.
    q = [int(e["quote_raw"]) for e in native]
    eligible = [e for e in native if int(e["quote_raw"]) >= QMIN]
    eligible_q = [int(e["quote_raw"]) for e in eligible]
    check(len(eligible_q)>0, "No amounts in scope.")

    def basket(floor):
        # Work in hundredths of a raw unit for exact continuous-rate comparison.
        fees = [max(x,100*floor) for x in eligible_q]
        return sum(fees), sum(f <= 2*x for f,x in zip(fees,eligible_q))

    before, within = basket(GUIDE)
    after, capped = basket(REVISED)
    check(capped == len(eligible_q), "The revised floor breaches the cap.")
    return {
        "scope": "Four.meme V2 launch venues, first 72 hours, transactions held fixed",
        "source_records": ["F05 (FM01, guide only)", "F22 (FM09, base fee only)"],
        "status": "Scenario repricing. Historical minimum and total charges unverified.",
        "pilot_tokens": len(ids), "verified_trade_legs": len(events),
        "non_native_excluded": len(events)-len(native),
        "native_legs": len(native), "native_tokens": len(nids),
        "native_at_creation": sum(e["creation_tx"]=="1" for e in native),
        "native_fund_checks": len(checkpoints),
        "base_fee_matches_one_percent_integer_truncation": len(native),
        "quote_bnb_counts": {
            "below_0.01": sum(x<QMIN for x in q),
            "0.01_to_below_0.05": sum(QMIN<=x<50*GUIDE for x in q),
            "0.05_or_above": sum(50*GUIDE<=x for x in q)
        },
        "cost_scope": "Quote leg as fee basis, excluding gas, extra fees and taxes.",
        "basket": {
            "threshold_bnb": 0.01, "legs": len(eligible), "distinct_tokens": len({e["sample_id"] for e in eligible}),
            "guide_floor_bnb": 0.001, "scenario_floor_bnb": 0.0002,
            "guide_within_2pct": within, "scenario_within_2pct": capped,
            "guide_total_bnb": round(float(D(before)/(100*UNIT)),5),
            "scenario_total_bnb": round(float(D(after)/(100*UNIT)),5),
            "change_pct": round(float(100*(D(after)/before-1)),2)
        },
        "warning": "Quantities are conditional on the pilot. Do not extrapolate to other tokens or infer behavioural effects."
    }


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--evidence", type=Path, required=True)
    args.add_argument("--dataset", type=Path, required=True)
    p = args.parse_args()
    print(json.dumps(compute(p.evidence,p.dataset),indent=2))
