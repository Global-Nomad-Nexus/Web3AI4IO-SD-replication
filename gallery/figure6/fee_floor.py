#!/usr/bin/env python3
"""Reproduce the supplementary documented-fee benchmark with the Python standard library.

Use --dataset path/to/hub/dataset or run from within the replication repository.
All monetary arithmetic uses Decimal. No transaction-level input, network, or model.
"""
import argparse
import csv
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
import re


RULES = "bsc/layer4/four_meme_mechanisms.csv"
AMOUNTS = tuple(map(D, ("0.01", "0.02", "0.05", "0.10")))
CEILING = D("0.02")
MICRO = D("0.000001")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rules(dataset):
    file = dataset / "data/ecosystem" / RULES
    [rights] = [r for r in read_csv(dataset / "metadata/rights_manifest.csv")
                if r["component"] == "ecosystem" and r["path"] == RULES]
    require(rights["allow_canonical_csv"] == "yes", "Review the current rights record.")
    raw = file.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    variants = [raw, lf, lf.replace(b"\n", b"\r\n")]
    require(rights["canonical_sha256"] in {sha256(b).hexdigest() for b in variants},
            "The L4 compilation differs from the reviewed file.")
    table = {r["fact_id"]: r for r in read_csv(file)}
    guide = table["F05"]
    require(guide["source_id"] == "FM01" and guide["evidence_type"] == "current_documentation",
            "Recheck the guide version.")
    match = re.search(r"one-percent platform trading fee with a stated minimum of ([0-9.]+) BNB",
                      guide["statement"])
    require(match is not None, "Review the new fee statement before using this illustration.")
    rate, floor = D("0.01"), D(match.group(1))
    fields = ("fact_id", "source_id", "source_url", "version_scope", "evidence_type",
              "source_section", "source_commit", "target_window_applicability")
    source = {
        "path": file.relative_to(dataset).as_posix(),
        "sha256": rights["canonical_sha256"],
        "source_revision": rights["source_revision"],
        "attribution": rights["attribution"],
        "terms": "metadata/rights_manifest.csv",
        "records": [{k: table[i][k] for k in fields} for i in ("F05", "F22")],
    }
    return rate, floor, source


def empirical_context(dataset):
    # Indicators count distinct tokens, never orders. They are not volume weights.
    sample = [r for r in read_csv(dataset / "products/token_age.csv")
              if r["platform"] == "four.meme" and int(r["age_h"]) == 24]
    require(len(sample) == len({r["series_id"] for r in sample}) == 70, "Review pilot scope.")
    n, m, u = (sum(r[k] == yes for r in sample) for k, yes in (
        ("creation_trade", "1"), ("active_ex_creation", "yes"), ("active", "yes")))
    require((n, m, u) == (49, 6, 52), "Review pilot indicators.")
    return {"source": "products/token_age.csv", "platform": "four.meme",
            "horizon_hours": 24, "tokens": len(sample), "purchase_at_creation": n,
            "trade_outside_creation": m, "both": n + m - u,
            "use": "Scope only. Indicators supply neither order amounts nor policy responses."}


def compute(dataset):
    rate, original, source = rules(dataset)
    q0 = min(AMOUNTS)

    def fee(q, floor):
        return max(rate * q, floor)

    def receipts(floor):
        return sum(fee(q, floor) for q in AMOUNTS)

    base = receipts(original)

    def solve(cap):
        # F(q)/q = max(rate, floor/q) is non-increasing in q.
        # Gross fees are non-decreasing in the floor, hence the endpoint solution.
        if cap < rate:
            return {"ceiling_pct": cap * 100, "feasible": False}
        floor = min(original, cap * q0)
        # Independent check on all 1,001 micro-BNB floors incl. the endpoints.
        # The illustrative solutions lie on this grid. No contract tick is assumed.
        candidates = (MICRO * i for i in range(int(original / MICRO) + 1))
        best = max((receipts(m), m) for m in candidates
                   if all(fee(q, m) <= cap * q for q in AMOUNTS))
        require(best == (receipts(floor), floor), "Grid verification failed.")
        return {"ceiling_pct": cap * 100, "feasible": True, "floor_bnb": floor,
                "kink_order_bnb": floor / rate,
                "basket_fees_bnb": best[0], "change_pct": (best[0] / base - 1) * 100}

    solution = solve(CEILING)
    m = solution["floor_bnb"]
    points = [{"order_bnb": q, "guide_fee_bnb": fee(q, original),
               "scenario_fee_bnb": fee(q, m),
               "guide_fee_pct": 100 * fee(q, original) / q,
               "scenario_fee_pct": 100 * fee(q, m) / q}
              for q in AMOUNTS]
    require([r["guide_fee_pct"] for r in points] == [10, 5, 2, 1], "Guide shares failed.")
    require([r["scenario_fee_pct"] for r in points] == [2, 1, 1, 1], "Scenario shares failed.")
    require(base == D("0.004") and solution["basket_fees_bnb"] == D("0.0019"),
            "Basket check failed.")
    return {
        "figure": "6f supplementary exercise", "title": "How high can a minimum fee be?",
        "scope": "Four.meme guide benchmark and hypothetical orders. No deployment claim.",
        "guide": {"rate_pct": rate * 100, "floor_bnb": original,
                  "kink_order_bnb": original / rate, "basket_fees_bnb": base},
        "problem": {"order_definition": "BNB notional before the platform fee",
                    "fee_bnb": "max(0.01 * order_bnb, floor_bnb)",
                    "objective": "Maximise total platform fees on one fixed order of each size.",
                    "constraint": "Keep the fee share at or below the ceiling for all q >= q_min.",
                    "q_min_bnb": q0, "ceiling_pct": CEILING * 100,
                    "floor_range_bnb": [0, original],
                    "method": "Exact monotone bound checked by exhaustive grid search.",
                    "verification_step_bnb": MICRO,
                    "verification_grid_size": 1 + int(original / MICRO)},
        "solution": solution, "orders": points,
        "sensitivity": [solve(D(s) / 100) for s in ("0.5", "1", "1.5", "2", "3", "5", "10")],
        "limitations": [
            "The hypothetical basket is unweighted by launches or trading activity.",
            "The ceiling excludes orders below 0.01 BNB.",
            "F22 distinguishes base protocol fees from other charges. Excludes gas, price impact, taxes and anti-sniper charges.",
            "No estimated order response, platform revenue forecast, participation effect or welfare result."
        ],
        "pilot_context": empirical_context(dataset), "source": source,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, help="Root of Web3AI4IO dataset")
    parser.add_argument("--output", type=Path, help="Write JSON here, default stdout")
    args = parser.parse_args()
    dataset = args.dataset
    if dataset is None:
        roots = [Path.cwd(), *Path(__file__).resolve().parents]
        dataset = next((p / "hub/dataset" for p in roots if (p / "hub/dataset").is_dir()), None)
        if dataset is None:
            parser.error("Supply --dataset path/to/hub/dataset")
    payload = json.dumps(compute(dataset), indent=2, ensure_ascii=False, default=float) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
