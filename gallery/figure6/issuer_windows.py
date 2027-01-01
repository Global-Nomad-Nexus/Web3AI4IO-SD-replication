"""Aggregate issuance around the Base notice and US CPI. Python 3.10+, standard library.

Run with --registry PATH_TO_REGISTRY_CSV. No addresses or row data are emitted.
All intervals are half open. The first timestamp is the announcement minute.
The next three are Base Status updates from public source BASE-NEWS-007.
"""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
import json

DAY = timedelta(days=1)
MINUTE = timedelta(minutes=1)


def utc(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


ORIGIN = utc("2026-10-09T13:48:00Z")
NOTICE = utc("2026-10-09T13:48:04.839Z")
RESUME = utc("2026-10-09T14:21:49.930Z")
CLOSE = utc("2026-10-09T19:15:21.597Z")
CPI = utc("2026-10-14T12:30:00Z")
CPI_TOTALS = {"clanker": (102, 97), "pump.fun": (13558, 20872), "four.meme": (2328, 2139)}
START = utc("2026-10-08T00:00:00Z")
END = START + 7 * DAY
# Published weekly counts and event totals validate the registry, role and windows.
EXPECTED = {"clanker": (1535, 275, 205, 249),
            "pump.fun": (330061, 98477, 52020, 49535),
            "four.meme": (35777, 1359, 4106, 4756)}
WEEK_HHI = {"clanker": 0.1975554117285064, "pump.fun": 0.0009307718885249384,
            "four.meme": 0.0030499485361150545}
ROLES = {"clanker": "TokenCreated.tokenAdmin", "pump.fun": "creator argument",
         "four.meme": "TokenCreate.creator"}


def describe(count):
    n = sum(count.values())
    squares = sum(v * v for v in count.values())
    peak = max(count.values(), default=0)
    return dict(launches=n, distinct=len(count), once=sum(v == 1 for v in count.values()),
                mean=n / len(count) if n else None,
                hhi=squares / n**2 if n else None,
                effective=n**2 / squares if n else None,
                top=peak, top_share=peak / n if n else None,
                peak_ties=sum(v == peak for v in count.values()),
                same_role_pair_share=(squares - n) / (n*(n-1)) if n > 1 else None)


def by_role(rows, start, stop):
    return Counter(addr for time, addr in rows if start <= time < stop)


def contrast(before, after):
    common = before.keys() & after.keys()
    pre_only = before.keys() - after.keys()
    post_only = after.keys() - before.keys()
    pre_max, post_max = max(before.values(), default=0), max(after.values(), default=0)
    top = {a for a, n in before.items() if n == pre_max}
    post_top = {a for a, n in after.items() if n == post_max}
    return dict(before=describe(before), after=describe(after),
                repeated_roles=len(common),
                repeated_pre=sum(before[a] for a in common),
                repeated_post=sum(after[a] for a in common),
                pre_only_roles=len(pre_only), pre_only_launches=sum(before[a] for a in pre_only),
                post_only_roles=len(post_only), post_only_launches=sum(after[a] for a in post_only),
                leaders_in_common=len(top & post_top),
                pre_leader_before=sum(before[a] for a in top),
                pre_leader_after=sum(after[a] for a in top))


def measure(name, rows, origin=ORIGIN):
    bridge = origin == ORIGIN
    width = DAY if bridge else timedelta(hours=10)
    before = by_role(rows, origin - width, origin)
    after = by_role(rows, origin, origin + width)
    week = Counter(a for _, a in rows)
    expected = EXPECTED[name] if bridge else EXPECTED[name][:2] + CPI_TOTALS[name]
    if (len(rows), len(week), sum(before.values()), sum(after.values())) != expected:
        raise ValueError("Registry totals differ from public aggregates")
    result = contrast(before, after)
    if abs(describe(week)["hhi"] - WEEK_HHI[name]) > 1e-12:
        raise ValueError("Role concentration differs from the published registry")
    # L = M*q, where M counts active roles and q is launches per active role.
    # The symmetric identity splits the interaction equally between the terms.
    # This accounting includes changing composition, not just repeat issuers.
    pre, post = result["before"], result["after"]
    breadth = (post["distinct"] - pre["distinct"]) * (pre["mean"] + post["mean"]) / 2
    intensity = (post["mean"] - pre["mean"]) * (pre["distinct"] + post["distinct"]) / 2
    delta = post["launches"] - pre["launches"]
    if abs(delta - breadth - intensity) > 1e-8:
        raise ValueError("Launch accounting failed")
    result["change"] = dict(launches=delta, breadth_term=breadth, mean_activity_term=intensity,
        common_roles=result["repeated_post"] - result["repeated_pre"],
        composition=result["post_only_launches"] - result["pre_only_launches"],
        relative_change_pct={k: 100*(post[k]/pre[k]-1)
                             for k in ("launches", "distinct", "mean", "hhi", "effective")},
        top_share_change_pp=100*(post["top_share"] - pre["top_share"]))
    earlier = by_role(rows, START, origin - width)
    first_observed = after.keys() - before.keys() - earlier.keys()
    result.update(role=ROLES[name], full_week=describe(week),
                  first_observed_since_oct8_roles=len(first_observed),
                  first_observed_since_oct8_launches=sum(after[a] for a in first_observed))
    result["phases"] = {}
    phases = [
            ("minute_start_to_notice", ORIGIN, NOTICE),
            ("notice_to_resumption", NOTICE, RESUME),
            ("resumption_to_closure", RESUME, CLOSE),
            ("closure_to_end", CLOSE, ORIGIN + DAY),
            ("notice_to_closure", NOTICE, CLOSE),
            ("first_hour", ORIGIN, ORIGIN + timedelta(hours=1)),
            ("first_six_hours", ORIGIN, ORIGIN + timedelta(hours=6)),
            ("remaining_eighteen_hours", ORIGIN + timedelta(hours=6), ORIGIN + DAY)] if bridge else [
            ("first_hour", CPI, CPI + timedelta(hours=1)),
            ("first_six_hours", CPI, CPI + timedelta(hours=6)),
            ("remaining_four_hours", CPI + timedelta(hours=6), CPI + width),
            ("full_ten_hours", CPI, CPI + width)]
    for label, start, stop in phases:
        prior = by_role(rows, start - DAY, stop - DAY)
        current = by_role(rows, start, stop)
        result["phases"][label] = dict(start=start.isoformat(), stop=stop.isoformat(),
                                        prior_day=describe(prior), event_day=describe(current))
    if bridge:
        result["exact_notice"] = contrast(by_role(rows, NOTICE - DAY, NOTICE),
                                          by_role(rows, NOTICE, NOTICE + DAY))
    result["omit_minute_zero"] = contrast(by_role(rows, origin - width + MINUTE, origin),
                                         by_role(rows, origin + MINUTE, origin + width))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, help="Locally reconstructed or authorised registry.csv")
    data = {name: [] for name in EXPECTED}
    with open(parser.parse_args().registry, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        fields = next(reader)
        p, t, a, s, r = map(fields.index, ("platform_id", "created_at_utc", "creator_address",
                                           "execution_status", "creator_role_definition"))
        for row in reader:
            name = row[p]
            ts = utc(row[t])
            if name not in data or not START <= ts < END:
                continue
            if not row[a] or row[s] != "success_committed" or not row[r].startswith(ROLES[name]):
                raise ValueError("Incomplete or unexpected registry record")
            addr = row[a] if name == "pump.fun" else row[a].lower()
            data[name].append((ts, addr))
    out = {"origin_utc": ORIGIN.isoformat(), "hours_each_side": 24,
           "source": "BASE-NEWS-007, https://status.base.org/incidents/3sryt3zgjxxk",
           "timing": "Public status messages only. Registry timestamps have block-time precision. Matched intervals start 24 h earlier.",
           "accounting": "L=M*q. Breadth=change in distinct roles M times average of the two period means q. Mean activity=change in q times average M. Both include composition change.",
           "interpretation": "Native roles. Recurrence within windows only. No ownership, exposure or causal claim.",
           "platforms": {p: measure(p, rows) for p, rows in data.items()}}
    out["cpi"] = {
        "origin_utc": CPI.isoformat(), "hours_each_side": 10,
        "source": "Consumer Price Index: September 2026, https://www.bls.gov/news.release/archives/cpi_10142026.htm",
        "timing": "Pre/post uses 02:30 to 12:30 and 12:30 to 22:30 UTC on 14 October. Matched phases compare 13 and 14 October at identical UTC times.",
        "interpretation": "Common release. All platforms share the timestamp. No untreated comparison is identified.",
        "platforms": {p: measure(p, rows, CPI) for p, rows in data.items()}}
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
