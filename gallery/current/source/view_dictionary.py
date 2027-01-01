"""Generate the derived-field dictionary. Ranges are empirical and specific to this edition."""
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parents[1]
FREQ={
 'weekly_presence':'platform and seven-date activity pattern, 8–14 Oct 2026 UTC',
 'adjacent_overlap':'platform and adjacent pair of UTC dates, 8–14 Oct 2026',
 'address_day_edges':'weekly rank by UTC date within platform',
 'age_summary':'scheduled metadata checkpoint across the historical subset',
 'creator_indices':'platform by UTC date or full week',
 'degree_histogram':'launch count per active address by platform and period',
 'event_panel':'public event by platform by relative minute',
 'frequency_by_event':'public event by platform by interval width',
 'participation':'platform across seven UTC dates',
 'token_age':'historical Solana token by scheduled checkpoint'}
FIELDS={
 'pattern':'seven flags|D followed by one binary flag per date from 8 to 14 October. A one indicates at least one launch.',
 'address_count':'addresses|Distinct recorded role addresses with this exact weekly pattern.',
 'weekly_launches':'launches|All launches by addresses in this pattern over the entire week.',
 'day_from':'UTC date|Earlier of the two days in this comparison.',
 'day_to':'UTC date|Following day, with the same platform definition.',
 'shared_addresses':'addresses|Distinct recorded roles active on both dates.',
 'distinct_addresses':'addresses|Distinct recorded roles active on at least one of the two dates.',
 'jaccard':'fraction|Intersection divided by union of active role sets on adjacent UTC dates.',
 'all_days_launches':'launches|Weekly issuance attributed to addresses active on each of the seven dates.',
 'all_days_share':'fraction|Share of weekly issuance attributed to addresses active on all seven dates.',
 'mean_jaccard':'fraction|Arithmetic mean of the six adjacent-day Jaccard similarities. Each pair has the same weight.',
 'platform':'category|Launch venue as recorded by the protocol.',
 'rank':'ordinal|Within-week rank by descending number of successful launches. Only the top two roles are shown. A tie uses address order.',
 'day':'UTC date|Calendar day within 8–14 October 2026.',
 'launches':'launches|Successful creations in the indicated cell. A zero is valid only with covered time.',
 'week_total':'launches|Weekly volume of the ranked role. Repeated by date. Do not sum across dates.',
 'checkpoint':'label|First decoding or scheduled age in hours. The initial request can lag creation.',
 'N':'attempts|All scheduled records including failed requests.',
 'observed':'responses|Usable response count.',
 'request_failed':'attempts|Attempts failing during retrieval.',
 'parse_failed':'attempts|Responses failing parsing or evidence checks.',
 'median_age_seconds':'seconds|Median time from creation to completion of all attempts including failures.',
 'window':'UTC period|One UTC date or all seven dates. Recompute ranks per period.',
 'addresses':'addresses|Count of distinct active addresses for the native recorded role.',
 'once':'addresses|Recorded roles with exactly one launch in this period.',
 'top1_count':'addresses|Ceiling of one percent of active addresses.',
 'top1_volume':'launches|Volume of the highest-ranked one percent, rounded up in address count.',
 'top_address':'launches|Largest launch count. This is a quantity and contains no address identifier.',
 'entropy_bits':'bits|Shannon entropy of launch shares in base two.',
 'entropy_normalised':'fraction|Entropy divided by log2 of the number of active addresses.',
 'gini':'coefficient|Gini of launches per active address, with the population denominator.',
 'hhi':'fraction|Sum of squared launch shares. Probability of the same role address on two draws with replacement.',
 'effective_addresses':'address equivalents|Reciprocal HHI.',
 'majority_k':'addresses|Minimum number of ranked addresses strictly exceeding half of issuance.',
 'majority_volume':'launches|Cumulative volume at that rank.',
 'volume_at_k_minus_1':'launches|Cumulative volume immediately below the threshold.',
 'launches_per_address':'launches|Number of creations assigned to an individual active role.',
 'n_addresses':'addresses|Frequency of this count in the address distribution.',
 'event':'category|Bridge withdrawal notice or initial US CPI publication.',
 'public_utc':'UTC instant|Public timestamp of the source notice or release.',
 'scope':'description|Service or macroeconomic scope. A common public event does not imply individual receipt.',
 'minute0_utc':'UTC instant|Beginning of the minute containing public time. Split or exclude a straddling bin for precise timing.',
 'minute':'minute offset|Left-closed minute relative to minute zero. Bridge uses −1440 to 1439. CPI uses −600 to 599.',
 'seconds':'seconds|Width of non-overlapping bins. For a given width each event window includes whole bins.',
 'bins':'intervals|Number of covered intervals including empty ones.',
 'empty':'intervals|Covered intervals without a creation.',
 'empty_pct':'percent|100 times empty divided by all complete intervals.',
 'n':'launches|Sum over a platform and event window, identical for each compatible width.',
 'max':'launches|Maximum number of creations in one bin at this frequency.',
 'active_any_day':'addresses|Active on at least one UTC date during the week.',
 'active_one_day':'addresses|Active on exactly one date, possibly several times.',
 'active_multiple_days':'addresses|Active on at least two dates. This measure depends on observed time since entry.',
 'active_all_days':'addresses|Active on all seven dates.',
 'record_id':'local key|Edition-local pseudonymous row series, ordered by frozen token identifier. Unsuitable for cross-release identity matching.',
 'actual_age_s':'seconds|Request completion minus successful creation even if the response was unusable.',
 'scheduled_age_s':'seconds|Scheduled retrieval minus creation. T0 follows initial decoding.',
 'state':'category|Outcome of the scheduled request. Failed attempts have no usable field response.'}
def main():
    out=[]
    for stem,unit in FREQ.items():
        with (ROOT/'derived'/(stem+'.csv')).open(encoding='utf8',newline='') as h: rows=list(csv.DictReader(h))
        for k in rows[0]:
            measure,definition=FIELDS[k].split('|')
            vals=[r[k] for r in rows if r[k]!='']
            try:
                nums=list(map(float,vals))
                ran=' to '.join([min(vals,key=float),max(vals,key=float)])
            except ValueError:
                un=sorted(set(vals))
                ran=' / '.join(un) if len(un)<=8 else f'{un[0]} to {un[-1]}'
            missing='Undefined with one active address.' if k=='entropy_normalised' else 'No nulls in this edition. Keep uncovered periods unknown.'
            if k in ['mean_jaccard','jaccard']:missing='Require covered days and nonempty unions. Leave missing when an interval lacks coverage.'
            if k=='pattern':ran='D0000001 to D1111111 (observed patterns only)'
            out.append(dict(view=stem+'.csv',field=k,grain=unit,rows=len(rows),unit=measure,observed_range_or_values=ran,example=vals[0],null_count=len(rows)-len(vals),missing_rule=missing,meaning=definition))
    with (ROOT/'derived-dictionary.csv').open('w',encoding='utf8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=out[0],lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print('Dictionary entries',len(out))
if __name__=='__main__':main()

