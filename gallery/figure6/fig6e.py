"""Reproduce the Figure 6e comparison diagnostics offline using Python and NumPy.

python fig6e.py hub/dataset > fig6e.json
Hourly observations start at the same minute of the hour as the event.
Every reported contrast is descriptive. No chain is labelled untreated.
"""
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

NAMES = ("clanker", "pump.fun", "four.meme")


def read(folder, name):
    with (folder / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def time_weights(d, target):
    """Minimum-norm simplex solution of min (d @ lambda - target)**2.

    With two comparison series, centering across platforms removes the
    intercept and reduces the loss to one squared difference (up to scale).
    Project the target onto the feasible interval. The minimum-norm weights
    are affine in d on their positive support, zero elsewhere.
    """
    target = np.clip(target, d.min(), d.max())
    keep = np.ones(d.size, dtype=bool)
    while True:
        x = d[keep]
        z = x - x.mean()
        v = np.full(x.size, 1.0 / x.size)
        if z @ z > 1e-20:
            v += (target - x.mean()) * z / (z @ z)
        if v.min() >= -1e-12:
            weights = np.zeros(d.size)
            weights[keep] = v.clip(0)
            weights /= weights.sum()
            assert abs(d @ weights - target) < 1e-7
            return weights
        keep[keep.copy()] = v > 0


def compare(counts, n):
    """SDID objective with intercepts, two comparison series, one focal series."""
    y = 100 * counts / counts[:, :n].mean(axis=1, keepdims=True)
    focal, a, b = y
    post = y.shape[1] - n
    diff = a - b
    x = diff[:n] - diff[:n].mean()
    u = (focal - b)[:n]
    # zeta = (N_focal * T_post)**(1/4) * sd(pre first differences of donors)
    zeta = post**0.25 * np.diff(y[1:, :n], axis=1).std(ddof=1)
    w = np.clip((np.mean(x * (u - u.mean())) + zeta**2) /
                (np.mean(x**2) + 2 * zeta**2), 0, 1)
    lam = time_weights(diff[:n], diff[n:].mean())
    mix = w * a + (1 - w) * b
    gaps = focal - mix
    pair = (focal - y[1:])[:, n:].mean(axis=1) - (focal - y[1:])[:, :n].mean(axis=1)
    slope = np.polyfit(np.arange(n), (focal - (a + b) / 2)[:n], 1)[0]
    out = dict(pre_bins=n, post_bins=post, changes_pct=y[:, n:].mean(axis=1) - 100,
               pair_did=pair, equal_did=pair.mean(), pre_equal_gap_slope=slope,
               equal_linear_detrended_gap=pair.mean() - slope * (n + post) / 2,
               zeta=zeta, unit_weights=[w, 1 - w], time_weights=lam,
               effective_pre_bins=1 / (lam @ lam), time_balance_error=diff[:n] @ lam - diff[n:].mean(),
               pre_rmse=np.sqrt(np.mean(gaps[:n]**2)),
               unit_weight_only_gap=gaps[n:].mean() - gaps[:n].mean(),
               sdid_gap=gaps[n:].mean() - gaps[:n] @ lam)
    return out, y, mix


def analyse(raw, n):
    hourly = raw.reshape(3, n * 2, 60).sum(axis=2)
    totals = hourly.reshape(3, 2, n).sum(axis=2)
    return hourly, dict(totals=totals, changes_pct=100 * (totals[:, 1] / totals[:, 0] - 1),
                        hourly_counts=hourly, relative_hour_start=list(range(-n, n)))


def bridge(raw, hours):
    main, y, mix = compare(hours, 24)
    # The last 6 pre-event hours are never used to estimate platform weights
    # or normalization. Only donor values from these hours inform time weights.
    holdout, test, pred = compare(hours[:, :24], 18)
    def rmse(x):
        return np.sqrt(np.mean((test[0, 18:] - x)**2))
    holdout.update(holdout_unit_rmse=rmse(pred[18:]), holdout_equal_rmse=rmse(test[1:, 18:].mean(axis=0)),
                   holdout_constant_rmse=rmse(100), holdout_pair_rmse=[rmse(t[18:]) for t in test[1:]])
    # Omit the announcement minute and the first pre minute to preserve duration.
    strict = np.stack([raw[:, 1:1440].sum(axis=1), raw[:, 1441:].sum(axis=1)], axis=1)
    change = 100 * (strict[:, 1] / strict[:, 0] - 1)
    keys = ["equal_did", "equal_linear_detrended_gap", "sdid_gap"]
    early, actual = compare(hours[:, :24], 12)[0], compare(hours[:, 12:36], 12)[0]
    return dict(hourly=main, placebo_minus6h=holdout,
                placebo_minus12h=early, symmetric_12h=actual,
                three_hour_bins=compare(hours.reshape(3, 16, 3).sum(axis=2), 8)[0],
                six_hour_bins=compare(hours.reshape(3, 8, 6).sum(axis=2), 4)[0],
                omit_minute_zero=dict(minutes_each_side=1439, totals=strict, changes_pct=change,
                                      equal_did=change[0]-change[1:].mean()),
                plot=dict(estimators=keys, main_points=[main[k] for k in keys],
                          paired_12h_points={name: [result[k] for k in keys]
                              for name, result in [("notice", actual), ("placebo", early)]},
                          hourly_index=y, hourly_comparison=mix, hourly_gap=y[0] - mix,
                          six_hour_start=list(range(-24, 24, 6)), six_hour_index=y.reshape(3, 8, 6).mean(axis=2),
                          six_hour_comparison=mix.reshape(8, 6).mean(axis=1)))


def parse(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def collect(folder):
    minute = read(folder, "products/calendar_event.csv")
    hourly = read(folder, "products/temporal_hours.csv")
    assert len(minute) == 12240 and len(hourly) == 504
    totals = {(r["platform"], parse(r["hour_utc"])): int(r["launches"]) for r in hourly}
    assert len(totals) == 504 and sum(totals.values()) == 367373
    notices = read(folder, "data/ecosystem/base/layer3/news_facts.csv")
    notice = next(r for r in notices if r["record_id"] == "BASE-NEWS-007")
    releases = read(folder, "data/ecosystem/shared/layer5/bls_initial_release.csv")
    cpi = next(r for r in releases if r["series"] == "CUUR0000SA0" and r["observation_date"] == "2026-09-01")
    output = dict(platforms=NAMES, contrast_order=NAMES[1:], units="points on a pre-mean 100 index",
                  interpretation="Entry comparisons only. No treatment or absence of exposure is established.")
    for event, n in [("bridge", 24), ("cpi", 10)]:
        rows = [r for r in minute if r["event"] == event]
        (stamp, zero, scope), = {(r["public_utc"], r["minute0_utc"], r["scope"]) for r in rows}
        start = parse(zero) - timedelta(hours=n)
        assert parse(zero) == parse(stamp).replace(second=0, microsecond=0)
        vals = []
        checked = 0
        for name in NAMES:
            sub = sorted((r for r in rows if r["platform"] == name), key=lambda r: int(r["minute"]))
            assert [int(r["minute"]) for r in sub] == list(range(-60*n, 60*n))
            counts = [int(r["launches"]) for r in sub]
            vals.append(counts)
            for j in range((-start.minute) % 60, len(counts) - 59, 60):
                assert sum(counts[j:j+60]) == totals[name, start + timedelta(minutes=j)]
                checked += 1
        raw = np.array(vals)
        time, record = analyse(raw, n)
        record.update(public_utc=stamp, minute0_utc=zero, scope=scope, matched_full_utc_hours=checked,
                      minute_zero_counts=raw[:, n*60])
        if event == "bridge":
            assert stamp.split("T")[1] in notice["event_time_or_period"]
            record.update(name="Base Mainnet proposals halted", source=notice["primary_source_url"],
                          chronology=notice["event_time_or_period"], diagnostic=bridge(raw, time))
        else:
            assert parse(stamp) == parse(cpi["release_embargo_end_utc"])
            record.update(name="Consumer Price Index: September 2026", source=cpi["source_url"],
                          interpretation="Common US release. No untreated platform in this panel.")
        output[event] = record
    return output


if __name__ == "__main__":
    print(json.dumps(collect(Path(sys.argv[1])), indent=2, allow_nan=False, default=lambda v: v.tolist()))
