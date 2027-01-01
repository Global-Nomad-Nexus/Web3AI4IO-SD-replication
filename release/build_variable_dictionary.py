"""Generate the paper's 42-table guide and 511-field dictionary from pinned inputs."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = '379fa57b7a29d1a69693ab3b8d17f3943933acb8'
UP = f'https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/{REV}/'
EVIDENCE = {'core': UP+'pilots/shilin_v2/reproduction/p4_sealed/data_dictionary.csv',
            'ecosystem': UP+'ecosystem-context/metadata/fields.csv'}
SCOPE_EVIDENCE = {'core': UP+'pilots/shilin_v2/reproduction/p4_sealed/data_manifest.csv',
                  'ecosystem': UP+'ecosystem-context/metadata/inventory.csv'}
# Safe numeric summaries: author-computed block statistics and official federal yields.
# Look at USD, volume, price or issuer-material fields in other sources only via
# documentation. No addresses, source extracts or complete provider prices enter here.
PROFILE_NUMERIC = {'rpc_transaction_counts_hourly', 'rpc_hourly_sample_selection',
                   'rpc_transaction_count_sample_blocks', 'treasury_10y'}
NUMERIC_CORE = {'expectation_at_day_start','observed_created_tokens','transaction_index',
    'outer_instruction_index','log_index','block_height_or_slot','delay_from_creation_seconds',
    'outcome_index','price','price_age_hours','history_resolution_seconds','resolution_seconds'}
FLAGS = {'in_formal_creation_cohort','legacy_observed_cohort','signature_same','is_settlement_point',
         'eligible_for_asof','required','historical_plan_created','current_activity_not_used_as_historical'}
FLOAT_CORE = {'expectation_at_day_start','price','price_age_hours','delay_from_creation_seconds'}
CALENDAR_FIELDS = {'date','utc_day','observation_date','publication_date','report date','verification date (utc)'}
GROUPS = ['Creation and prediction-market records','Solana ecosystem','Shared economic environment',
          'Base ecosystem','BNB Smart Chain ecosystem']

def read_csv(path, delimiter=','):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=delimiter))

def logical_type(field, native):
    f=field.lower()
    if f in CALENDAR_FIELDS: return 'calendar date'
    if f.endswith('_utc') or f=='release_embargo_end_local': return 'date/time at source precision'
    if f.endswith('_json'): return 'JSON in string'
    if f in FLAGS: return 'flag (native encoding)'
    if f in NUMERIC_CORE: return 'decimal' if f in FLOAT_CORE else 'integer'
    return {'Text':'text','Integer':'integer','Float':'decimal','Boolean':'flag'}.get(native,native)

def unit(field, native, path):
    f=field.lower()
    if f=='slot' or f=='block_height_or_slot': return 'native block/slot index'
    if f=='price' or f=='expectation_at_day_start': return 'outcome-price scale; see price_unit'
    if f.endswith('_utc') or f=='verification date (utc)': return 'UTC at recorded precision'
    if f=='release_embargo_end_local': return 'US Eastern local time'
    if f in CALENDAR_FIELDS: return 'calendar date at source precision'
    if f.endswith('_seconds'): return 'seconds'
    if f.endswith('_hours'): return 'hours'
    if f in ('market_cap_usd','market_cap_current_usd','market_cap_estimated_usd','total_market_cap_usd','liquidity_usd','volume_24h_usd','volume_24h_reported_usd','reported_spot_volume_usd_1d'): return 'USD'
    if f=='price_usd': return 'USD per asset'
    if f.startswith(('open_','high_','low_','close_')):
        q=f.split('_')[-1].upper(); return q+' per base asset'
    if f in ('volume_sol','volume_usdt','quote_volume_usdc','taker_buy_quote_volume_usdc'): return f.split('_')[-1].upper()
    if f in ('circulating_supply','volume_base_asset','taker_buy_volume_base_asset'):return 'units of the named base asset'
    if f in ('value','initial_value'):
        if path.startswith('base/'): return 'row unit: ETH (fees) or transactions (count)'
        if path.endswith('macro_observations.csv'): return 'EFFR: percent per annum; CUUR0000SA0: CPI index (1982–84 = 100); LNS14000000: percent'
        return 'CUUR0000SA0: CPI index (1982–84 = 100); LNS14000000: percent'
    if f.endswith('_percent'):return 'percent'
    if f in ('sampling_fraction','inclusion_probability','failed_transaction_share_estimate'): return 'fraction'
    if f=='rolling_24h_return_std': return 'unannualized standard deviation of hourly log returns'
    if f=='log_return_1h':return 'natural log price ratio, dimensionless'
    if f=='tps_estimate':return 'transactions per second'
    if f in ('sampled_blocks','population_blocks','sample_size'):return 'blocks'
    if f=='observed_created_tokens':return 'tokens'
    if f=='trade_count':return 'trades'
    if f in ('rank','transaction_index','log_index','outer_instruction_index','outcome_index'):return 'ordinal'
    if f=='return_observations':return 'hourly returns'
    if 'transaction_count' in f: return 'transactions'
    if f in FLAGS: return 'flag'
    if f=='allowed_value':return 'field-specific JSON value; see field_name and value_type'
    if native in ('Float','Integer'):return 'see field definition'
    return 'not a measured quantity'

def clock(field):
    f=field.lower()
    if f in ('publication_timestamp_utc','published_at_utc','publication_date','report date','release_embargo_end_utc','release_embargo_end_local','rule_known_from_utc'):return 'publication or known-from clock; retain stated precision'
    if f in ('effective_information_time_utc','available_at_utc'):return 'earliest eligible information time under the table convention'
    if f in ('observed_at_utc','verification date (utc)','source_retrieved_at_utc','retrieved_at_utc','archive_capture_utc','snapshot_at_utc','rules_snapshot_at_utc') or f.startswith('actual_request_') or f=='actual_completed_at_utc':return 'collection, retrieval or capture clock'
    if f in ('observation_date','observation_time_utc'):return 'economic reference date or market observation time'
    if f in ('document_date_utc','documented_at_utc','date','date_meaning'):return 'source-specific documentary date; effective deployment may be unknown'
    if f in ('semantic_valid_from_utc','semantic_valid_to_utc','onchain_effective_at_utc','deployment_time_utc'):return 'applicability or effective time, where established'
    if f=='anchor_time_utc' or f=='utc_day':return 'analysis anchor'
    if f in ('scheduled_at_utc','earliest_allowed_at_utc'):return 'scheduled follow-up time'
    if f.endswith('_utc'): return 'source-specific event or interval time; see definition'
    return 'see the table clock'

def canonical_observations(ecosystem, record, approved):
    """Read only allowlisted numeric-study samples. A checksum ties actual examples to the release."""
    if record['component']!='ecosystem' or approved!='yes': return []
    path=ecosystem/record['path']
    if hashlib.sha256(path.read_bytes()).hexdigest()!=record['canonical_sha256']:
        raise ValueError(f'Unexpected input bytes: {path}')
    return read_csv(path)

def grouped_values(field, rows):
    groups=defaultdict(list)
    for row in rows:
        if row[field]:
            groups[(row.get('series') or row['metric'], row['unit'])].append(Decimal(row[field]))
    return sorted(groups.items())

def field_example(f, typ, u, table, observed, study, name):
    if observed and not any(r[f] for r in observed):
        return '<empty in every stored row>', 'observed completeness in eligible CSV'
    if f==study['key_field']:
        selected=study['example']
        if study['example_status']=='observed in eligible CSV':
            if not any(r[f]==selected.replace(',','') for r in observed):
                raise ValueError(f'Expected reference example absent: {name}/{f}')
        return selected,study['example_status']
    if f in ('value','initial_value') and observed and ('series' in observed[0] or 'metric' in observed[0]):
        by_series = grouped_values(f,observed)
        return ' | '.join(f'{series}: {values[0]} {unit}' for (series,unit),values in by_series), 'observed in eligible CSV; first nonempty per series or metric; units preserved'
    if Path(name).stem in PROFILE_NUMERIC and typ in ('integer','decimal') and f!='slot':
        first=next((r[f] for r in observed if r[f]),'')
        if first:return first,'observed in eligible CSV; first nonempty in stored order'
    if observed and f in ('series','unit','frequency','source_metric') and f in observed[0]:
        return ' | '.join(sorted({r[f] for r in observed if r[f]})), 'observed categorical labels in eligible CSV'
    if f=='field_name':return 'description','published tracked field'
    if f=='checkpoint':return 'T24','published planned checkpoint'
    if typ=='calendar date':return 'YYYY-MM-DD','illustrative format'
    if typ.startswith('date/time'): return ('YYYY-MM-DD [time if known]' if f in ('document_date_utc','documented_at_utc','published_at_utc') else 'YYYY-MM-DDThh:mm:ss[.sss]Z') if f!='release_embargo_end_local' else 'date and local time (US Eastern)', 'illustrative format'
    if typ in ('integer','decimal'):return '<'+typ+': '+u+'>','illustrative format'
    if f.lower() in FLAGS:return '<recorded flag>','illustrative format'
    if f.lower().endswith('_json'):return '<serialized JSON>','illustrative format'
    n=f.lower()
    if n.endswith(('_status','_state')) or n in ('status','primary_reason','feature_readiness','presence','review_status','value_type'):return '<'+f.replace('_',' ')+' category>','illustrative format'
    if n.endswith('_ref') or n in ('source_ref','raw_ref','rules_ref','evidence_ref'):return '<archived evidence reference>','illustrative format'
    if 'sha256' in n or n=='value_hash':return '<digest in source encoding>','illustrative format'
    if 'address' in n or n in ('fee_payer','tx_sender_or_signer','creation_tx_hash_or_signature','token_id'):return '<chain-qualified or native identifier>','illustrative format; real identifier withheld'
    if n in ('question','allowed_value','initial_name','initial_symbol','slug','change_title','outcome_label'):return '<'+f.replace('_',' ')+' as recorded>','illustrative format; source value withheld'
    if n=='unit' or n=='price_unit':return '<unit label>','illustrative format'
    if 'uri' in n or n.endswith('_url') or n=='source url':return '<source locator>','illustrative format'
    if n.endswith('id') or n.endswith('_key') or n.endswith('_ref'):return '<'+f.replace('_',' ')+'>','illustrative format'
    return '<'+f.replace('_',' ')+' in source encoding>','illustrative format'

def value_domain(f, typ, u, file, observed):
    if f in ('value','initial_value') and observed and ('series' in observed[0] or 'metric' in observed[0]):
        bounds=[f'{label}: {min(vals)} to {max(vals)} {unit}' for (label,unit),vals in grouped_values(f,observed)]
        return 'observed min–max within each series/metric and unit', ' | '.join(bounds)
    if observed and (typ=='calendar date' or typ=='date/time at source precision'):
        values={r[f] for r in observed if r[f]}
        dates=sorted({v[:10] for v in values if len(v)>=10 and v[4:5]=='-' and v[7:8]=='-'})
        if dates and all(len(v)>=10 and v[:10] in dates for v in values):
            return 'observed calendar-day span of this field', f'{dates[0]} to {dates[-1]}; retains day only in this summary'
        if not values:return 'unobserved in frozen file','All rows are blank for this field.'
    if Path(file).stem in PROFILE_NUMERIC and typ in ('integer','decimal') and f!='slot':
        v=[Decimal(row[f]) for row in observed if row[f]]
        if v:return 'observed min–max', f'{min(v)} to {max(v)}'
    if f=='checkpoint':return 'study design','T0, T24, T48, T72'
    if f in ('price','expectation_at_day_start'): return 'eligibility constraint','0 to 1 for eligible prices; missing remains distinct from zero'
    if f=='history_resolution_seconds':return 'mapped design values','300 or 1800 seconds'
    if f=='resolution_seconds':return 'design categories','0 marks settlement; 300 or 1800 seconds in the selected mapped series'
    if u=='fraction':return 'scale','0 to 1 inclusive'
    if typ=='flag (native encoding)':return 'logical domain','two logical states where defined; keep source missing/status separate'
    return 'scope only','No empirical value range asserted; see sample_scope and field definition.'

def tex(s):
    translates={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','–':'--','’':"'",'<':r'\textless{}','>':r'\textgreater{}'}
    return ''.join(translates.get(c,c) for c in str(s))

def render_tex(profiles, tables):
    prefix=r"""\section{Variable dictionary and observation clocks}
\label{app:variable_dictionary}
\providecommand{\SDVariableDictionaryURL}{https://github.com/sunshineluyao/Web3AI4IO-SD-replication/blob/main/release/variable_dictionary.csv}
A launch, a report about a launch and a price observed near the launch enter the resource on different clocks. The guide below shows how to read one field in each of the 42 frozen tables. The accompanying \href{\SDVariableDictionaryURL}{field dictionary (CSV)} gives the same information for all 511 fields, including their types, units, available ranges, missing-value conventions and evidence. The file names and keys in Appendix~\ref{app:files} identify the corresponding tables. Format examples illustrate the field without revealing an address, third-party wording or a provider's restricted price.

The three platforms share a creation cohort from 8 through 14 October 2026 UTC. The 367,373 creations are irregular events. Grouping their timestamps by minute produces minute counts over covered intervals. Hourly candles describe a chain's reference asset; monthly CPI observations have a reference month and a separate release time. Neither series records a newly issued token's minute price. Conversely, one economic release may be relevant to many launches without adding independent macroeconomic observations.

Four scheduled checkpoints for 4,668 historical Solana tokens give 18,672 opportunities to observe metadata. Eight tracked fields for each of 16,736 observed JSON responses give 133,888 field records. The two tables with 6,156,902 rows count candidate token--mapping evaluations. These denominators distinguish issue volume, collection opportunities and contextual associations. Token-level trading outcomes, later event weeks and any proposed extension through 31 December 2026 require their own observations and coverage.
"""
    parts=[prefix]
    groups={g:[] for g in GROUPS}
    for name,row in profiles.items():
        group=('Creation and prediction-market records' if name.startswith('core/') else
               {'solana':GROUPS[1],'shared':GROUPS[2],'base':GROUPS[3],'bsc':GROUPS[4]}[name.split('/')[1]])
        groups[group].append((name,row))
    for group,items in groups.items():
        parts+=['\n\\begingroup\\small\n',r'\setlength{\tabcolsep}{3pt}'+'\n',r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{.275\textwidth}>{\raggedright\arraybackslash}p{.31\textwidth}>{\raggedright\arraybackslash}p{.38\textwidth}@{}}'+'\n',
                '\\caption{'+tex(group)+'. Table units, coverage and example fields.}\\\\\n']
        head=r'\toprule Table, frequency and rows & Sample scope & Field, example and meaning \\\midrule'+'\n'
        parts += [head,r'\endfirsthead'+'\n',head,r'\endhead\bottomrule\endfoot'+'\n']
        for name,row in items:
            hint='Format' if row['example_status'].startswith('illustrative') else 'Example'
            field=r'\nolinkurl{'+row['key_field']+'}'
            a=r'\textbf{'+tex(row['short_name'])+r'}\newline '+tex(row['cadence'])+r'\newline '+format(tables[name]['source_rows'],',')+' rows'
            b=tex(row['sample_scope'])
            c=field+' ('+tex(row['key_unit'])+r').\newline '+hint+': '+tex(row['example'])+'. '+tex(row['interpretation'])
            parts += [a+' & '+b+' & '+c+r' \\'+'\n'+r'\addlinespace[2pt]'+'\n']
        parts += [r'\end{longtable}\endgroup'+'\n']
    return ''.join(parts)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--schema-dir',type=Path,default=HERE,help='Directory containing the pinned table_schema.json and governance and table manifests.')
    a.add_argument('--ecosystem',type=Path,required=True,help='Root of restored canonical ecosystem CSVs (source revision 379fa57b).')
    a.add_argument('--out',type=Path,required=True)
    a.add_argument('--tex',type=Path,help='Optional output for the printable appendix.')
    args=a.parse_args()
    schema=json.loads((args.schema_dir/'table_schema.json').read_text())
    tables={t['component']+'/'+t['path']:t for t in schema}
    manifest={t['component']+'/'+t['path']:t for t in read_csv(args.schema_dir/'table_manifest.csv')}
    rights={r['component']+'/'+r['path']:r for r in read_csv(args.schema_dir/'rights_manifest.csv')}
    profiles={r['component_path']:r for r in read_csv(HERE/'variable_tables.tsv','\t')}
    notes={r['field']:r['definition'] for r in read_csv(HERE/'core_variable_notes.tsv','\t')}
    if set(tables)!=set(manifest) or set(tables)!=set(profiles) or set(tables)!=set(rights) or len(tables)!=42:
        raise ValueError('Input catalogues must describe the same 42 tables.')
    rows=[]
    for key, spec in tables.items():
        study,rights_row,record=profiles[key],rights[key],manifest[key]
        if study['key_field'] not in {x[0] for x in spec['fields']}: raise ValueError(key)
        if record['canonical_sha256']!=rights_row['canonical_sha256']:raise ValueError(key)
        observed=canonical_observations(args.ecosystem,record,rights_row['allow_canonical_csv'])
        if observed and (len(observed)!=spec['source_rows'] or list(observed[0])!=[f[0] for f in spec['fields']]):
            raise ValueError(f'Eligible table may be from another version: {key}')
        for field,storage,description in spec['fields']:
            typ=logical_type(field,storage)
            u=unit(field,storage,spec['path'])
            if field==study['key_field']:u=study['key_unit']
            definition=notes.get(field,description) if spec['component']=='core' else description
            if 'Source field or deterministic derivation' in definition:raise ValueError('Missing definition: '+field)
            domain_type,domain=value_domain(field,typ,u,spec['path'],observed)
            ex,ex_status=field_example(field,typ,u,spec,observed,study,key)
            missing='Empty is unavailable or inapplicable; use the coverage, reason or status fields of this table. An observed zero remains a value.'
            if observed:
                missing=f'{sum(r[field]=="" for r in observed)} of {len(observed)} stored fields are empty. '+missing
            rows.append(dict(component=spec['component'],table=spec['path'],field=field,rows=spec['source_rows'],
                  record_unit=spec['unit'],frequency=study['cadence'],scope_kind='observation window or sampled population',
                  sample_scope=study['sample_scope'],csv_schema_type=storage,interpretive_type=typ,definition=definition,unit=u,
                  field_clock=clock(field),range_kind=domain_type,value_domain=domain,example=ex,example_status=ex_status,
                  missing=missing,
                  source_revision=REV,table_sha256=record['canonical_sha256'],dictionary_evidence=EVIDENCE[spec['component']],
                  scope_evidence=SCOPE_EVIDENCE[spec['component']]))
    if len(rows)!=511 or len({(r['component'],r['table'],r['field']) for r in rows})!=511:raise ValueError('Wrong field inventory')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    if args.tex:
        args.tex.parent.mkdir(parents=True,exist_ok=True)
        args.tex.write_text(render_tex(profiles,tables),encoding='utf8')
    print(f'{len(tables)} tables; {len(rows)} unique field entries.')

if __name__=='__main__':main()
