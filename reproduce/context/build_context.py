"""Offline companion tables using only the released dataset. Python 3.9+.
python3 build_context.py --dataset hub/dataset --output context_tables
"""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from hashlib import sha256
import argparse, csv, json


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dt(s):
    x=datetime.fromisoformat(s.replace('Z','+00:00'))
    if x.tzinfo is None:
        raise ValueError('Expected a timestamp with offset')
    return x.astimezone(timezone.utc)


def utc(t):
    return t.isoformat().replace('+00:00','Z')


def day(s):
    return dt(s+'T00:00:00Z')


DESCRIPTIONS = {
    'chain':'L1 chain key. Also joins chain_scope.csv with platform.',
    'platform':'L1 platform key. Does not identify an account.',
    'hour_utc':'L1 hour start in UTC.',
    'launches':'L1 outcome. Successful launches in this hour or minute.',
    'edges':'L1 outcome. Distinct issuing role addresses in the hour.',
    'event':'L1 design label for retrospective alignment, never a forecast feature.',
    'minute':'Signed offset in minutes from the public notice minute. Design only.',
    'series_id':'L1 grouped public series key. No calendar mapping or native ID.',
    'age_h':'L1 elapsed hours ending a successive 24-hour interval.',
    'creation_trade':'L1 indicator of a purchase in the creation transaction.',
    'active':'L1 any verified exchange at tracked venues during the interval.',
    'active_ex_creation':'L1 activity excluding the creation transaction.',
    'event_count_scope':'L1 counts complete or lower bound. Binary activity itself is resolved.',
    'context_at_utc':'Cutoff at hour or minute start. Token-age uses one common cohort opening.',
    'l2_retro_start_utc':'Start of the previous closed Solana hour or Base day. Retrospective only.',
    'l2_retro_end_utc':'Exclusive end of that interval. Publication time is not established.',
    'l2_retro_sol_tx_estimate':'Solana RPC estimated transactions in the previous completed UTC hour.',
    'l2_retro_sol_tx_se':'Sampling standard error of the preceding transaction estimate.',
    'l2_retro_base_tx':'Previous UTC day Base transactions under the growthepie definition.',
    'l2_retro_base_fees_eth':'Previous UTC day Base network fees in ETH under the growthepie definition.',
    'l3_base_notice_prior':'First Base bridge notice strictly earlier than cutoff. Common clock, no exposure claim.',
    'l3_base_notice_utc':'Timestamp of the first Base notice once public. Distinct from resolution.',
    'l3_chain_prior_timed':'Cumulative local facts with exact publication timestamp before cutoff. Zero can reflect missing clocks.',
    'l3_chain_latest_utc':'Most recent of those exact publication timestamps.',
    'l3_retro_lagged_dates':'Count of date-only local reports whose nominal date plus 48 h precedes the cutoff. Descriptive only.',
    'l4_prior_doc_count':'Local statements with UTC document day ending strictly before cutoff. Excludes BSC mixed dates. No enforcement claim.',
    'l5_cpi_reference':'Reference month of the prior BLS CPI release, keyed by first day.',
    'l5_cpi_release_utc':'CPI release embargo end strictly before cutoff.',
    'l5_cpi':'BLS CUUR0000SA0 index, 1982–1984 = 100. Archived initial release.',
    'l5_unemployment_reference':'Reference month of the prior US unemployment release, keyed by first day.',
    'l5_unemployment_release_utc':'Unemployment release embargo end strictly before cutoff.',
    'l5_unemployment':'BLS LNS14000000 US unemployment rate in percent. Archived initial release.',
    'l5_global_generated_utc':'Generation of CoinSpectrum global snapshot.',
    'l5_global_capture_utc':'Archival evidence of the global snapshot strictly before cutoff.',
    'l5_global_cap_usd':'CoinSpectrum total cryptocurrency market capitalisation in USD. One snapshot.',
    'l5_assets_generated_utc':'Generation of CoinSpectrum cryptocurrency category snapshot.',
    'l5_assets_capture_utc':'Archival evidence of the asset snapshot strictly before cutoff.',
    'l5_btc_cap_usd':'BTC market capitalisation in USD at that snapshot.',
    'l5_eth_cap_usd':'ETH market capitalisation in USD at that snapshot.',
    'l5_sol_cap_usd':'SOL market capitalisation in USD at that snapshot.',
    'l3_facts':'All local reports in the corpus. Static coverage only.',
    'l3_exact_publication':'Local reports with exact publication timestamps in the corpus.',
    'l3_date_only':'Local reports with only a publication date in the corpus.',
    'l4_statements':'All local statements counted once, excluding overlapping Solana views.',
    'l4_utc_document_dates':'Statements with UTC document dates, counting rows rather than unique dates.',
    'l4_mixed_timeline_matches':'BSC statements linked to mixed-meaning timeline dates. Excluded from UTC joins.',
    'l4_enforcement':'Unknown. No contract activation is imputed.'
}


def build(ds,out):
    if ds.resolve() in [out.resolve(),*out.resolve().parents]:
        raise ValueError('Select a companion directory outside the dataset.')
    out.mkdir(parents=True,exist_ok=True)
    platforms={'solana':'pump.fun','base':'clanker','bsc':'four.meme'}
    h=timedelta(hours=1)
    d=timedelta(days=1)
    t0=day('2026-10-08')
    product=lambda k:read(ds/'products'/(k+'.csv'))
    src={}
    sources=[]
    for r in read(ds/'metadata/rights_manifest.csv'):
        if r['allow_canonical_csv']!='yes' or r['component']!='ecosystem':
            continue
        path=r['path']
        f=ds/'data/ecosystem'/path
        lf=f.read_bytes().replace(b'\r\n',b'\n')
        assert r['canonical_sha256'] in (sha256(lf).hexdigest(),sha256(lf.replace(b'\n',b'\r\n')).hexdigest())
        src[path]=read(f)
        use='linked context'
        if 'sample_selection' in path or 'sample_blocks' in path: use='Solana sample validation'
        if 'window-' in path: use='overlapping documentary view, excluded from counts'
        if 'timeline' in path: use='scope counts only, mixed date meanings'
        if any(k in path for k in ('coinmetrics','treasury','macro_observations')):
            use='no verified publication time, excluded from release-time joins'
        sources.append(dict(path='data/ecosystem/'+path,rows=len(src[path]),use=use,
            attribution=r['attribution'],terms=r['license_or_basis'],conditions=r['release_conditions'],
            source_revision=r['source_revision'],canonical_sha256=r['canonical_sha256']))
    assert len(src)==19
    write(out/'sources.csv',sources)
    blocks=src['solana/layer2/rpc_transaction_count_sample_blocks.csv']
    selection=src['solana/layer2/rpc_hourly_sample_selection.csv']
    key=lambda r:(r['hour_start_utc'],r['slot'])
    assert len(blocks)==len({key(r) for r in blocks})==len(selection)==12000
    assert {key(r) for r in blocks}=={key(r) for r in selection}
    sizes=Counter()
    counts=Counter()
    for r in blocks:
        sizes[dt(r['hour_start_utc'])]+=1
        counts[dt(r['hour_start_utc'])]+=int(r['transaction_count'])
    sol={dt(r['hour_start_utc']):r for r in src['solana/layer2/rpc_transaction_counts_hourly.csv']}
    for t,r in sol.items():
        assert sizes[t]==int(r['sampled_blocks'])==50 and counts[t]==int(r['sample_transaction_count'])
        assert dt(r['hour_end_utc'])==t+h
    base=defaultdict(dict)
    for r in src['base/layer2/chain_metrics.csv']:
        base[day(r['date_utc'])][r['metric']]=r['value']
    news={}; rules={}; scope=[]
    fm_dates={r['source_id'] for r in src['bsc/layer4/four_meme_timeline.csv']}
    for chain,platform in platforms.items():
        facts=src[chain+'/layer3/news_facts.csv']
        exact=[dt(r['published_at_utc']) for r in facts if r.get('published_at_utc')]
        dated=[day(r.get('Report date') or r['publication_date']) for r in facts if not r.get('published_at_utc')]
        news[chain]=exact,dated
        docs=src[chain+'/layer4/'+('four_meme_mechanisms' if chain=='bsc' else 'mechanism-facts')+'.csv']
        rules[chain]=[day(r['document_date_utc']) for r in docs if r.get('document_date_utc')]
        scope.append(dict(chain=chain,platform=platform,l3_facts=len(facts),
            l3_exact_publication=len(exact),l3_date_only=len(dated),l4_statements=len(docs),
            l4_utc_document_dates=len(rules[chain]),
            l4_mixed_timeline_matches=sum(r.get('source_id') in fm_dates for r in docs),
            l4_enforcement='unknown'))
    assert sum(r['l4_statements'] for r in scope)==121
    write(out/'chain_scope.csv',scope)
    macro=lambda name:src['shared/layer5/'+name+'.csv']
    releases=defaultdict(list)
    for r in macro('bls_initial_release'):
        releases[r['series']].append((dt(r['release_embargo_end_utc']),r))
    assets=macro('coinspectrum_assets')
    [glob]=macro('coinspectrum_global')
    assert len({(x['generated_at_utc'],x['archive_capture_utc']) for x in assets})==1
    assert {x['symbol'] for x in assets}=={'BTC','ETH','SOL'}
    events=product('calendar_event')
    clocks={r['event']:dt(r['public_utc']) for r in events}
    assert all(clocks[r['event']]==dt(r['public_utc']) for r in events)
    bridge=clocks['bridge']
    [incident]=[r for r in src['base/layer3/news_facts.csv'] if r['record_id']=='BASE-NEWS-007']
    assert bridge.strftime('%H:%M:%S.%f')[:12] in incident['event_time_or_period']
    assert bridge<dt(incident['published_at_utc'])
    assert clocks['cpi']==max(t for t,_ in releases['CUUR0000SA0'])
    def features(chain,t):
        # Prior realised intervals are retrospective controls, never treated as
        # timestamped publications. At a boundary, the preceding interval ended.
        z=dict(context_at_utc=utc(t),l2_retro_start_utc='',l2_retro_end_utc='',
               l2_retro_sol_tx_estimate='',l2_retro_sol_tx_se='',
               l2_retro_base_tx='',l2_retro_base_fees_eth='')
        if chain=='solana':
            end=t.replace(minute=0,second=0,microsecond=0)
            a=sol.get(end-h)
            if a:
                z.update(l2_retro_start_utc=utc(end-h),l2_retro_end_utc=utc(end),
                         l2_retro_sol_tx_estimate=a['transaction_count_estimate'],
                         l2_retro_sol_tx_se=a['transaction_count_standard_error'])
        if chain=='base':
            end=t.replace(hour=0,minute=0,second=0,microsecond=0)
            a=base.get(end-d)
            if a:
                z.update(l2_retro_start_utc=utc(end-d),l2_retro_end_utc=utc(end),
                         l2_retro_base_tx=a['network_transaction_count_provider_defined'],
                         l2_retro_base_fees_eth=a['network_fees_provider_defined'])
        # The first notice and the later resolution update have distinct clocks.
        exact,dated=news[chain]
        prior=[x for x in exact if x<t]
        z.update(l3_base_notice_prior=int(bridge<t),l3_base_notice_utc=utc(bridge) if bridge<t else '',
                 l3_chain_prior_timed=len(prior),l3_chain_latest_utc=utc(max(prior)) if prior else '',
                 l3_retro_lagged_dates=sum(x+2*d<t for x in dated),
                 l4_prior_doc_count=sum(x+d<t for x in rules[chain]) if rules[chain] else '')
        for name,series in [('cpi','CUUR0000SA0'),('unemployment','LNS14000000')]:
            at,r=max((x,r) for x,r in releases[series] if x<t)
            z.update({'l5_'+name+'_reference':r['observation_date'],
                      'l5_'+name+'_release_utc':utc(at),'l5_'+name:r['initial_value']})
        for cat,rows in [('global',[glob]),('assets',assets)]:
            stamp=rows[0]
            gen=dt(stamp['generated_at_utc'])
            cap=dt(stamp['archive_capture_utc'])
            assert gen<=cap
            ok=cap<t
            z['l5_'+cat+'_generated_utc']=utc(gen) if ok else ''
            z['l5_'+cat+'_capture_utc']=utc(cap) if ok else ''
            for a in rows:
                z['l5_'+a.get('symbol','global').lower()+'_cap_usd']=(a.get('market_cap_usd') or a['total_market_cap_usd']) if ok else ''
        return z

    specs=[('temporal_hours',product('temporal_hours'),['chain','platform','hour_utc','launches','edges'],504),
           ('calendar_event',events,['chain','platform','event','minute','launches'],12240),
           ('token_age',product('token_age'),['chain','platform','series_id','age_h','creation_trade','active','active_ex_creation','event_count_scope'],630)]
    qa=dict(eligible_sources_verified=len(src),scope=scope,products={})
    for name,rows,columns,size in specs:
        result=[]
        for r in rows:
            c=r['chain']
            assert platforms[c]==r['platform']
            if name=='temporal_hours':
                t=dt(r['hour_utc'])
            elif name=='calendar_event':
                t=dt(r['minute0_utc'])+timedelta(minutes=int(r['minute']))
            else:
                t=t0  # Deliberately common. No launch date inferred from any token.
            result.append({**{k:r[k] for k in columns},**features(c,t)})
        nkeys=3 if name=='temporal_hours' else 4
        assert len(result)==size==len({tuple(r[k] for k in columns[:nkeys]) for r in result})
        for r in result:
            t=dt(r['context_at_utc'])
            assert all(dt(v)<t for k,v in r.items() if k.startswith(('l3_','l5_')) and k.endswith('_utc') and v)
            assert not r['l2_retro_end_utc'] or dt(r['l2_retro_end_utc'])<=t
            assert r['l3_base_notice_prior']==int(bridge<t)
            assert (dt(r['l5_cpi_release_utc'])==clocks['cpi'])==(t>clocks['cpi'])
            if name=='calendar_event' and int(r['minute'])==0:
                assert t<=clocks[r['event']]
            if name=='token_age':
                assert t==t0
        write(out/(name+'_context.csv'),result)
        qa['products'][name]=dict(rows=size,unique_keys=size,release_time_violations=0,
            future_interval_violations=0,nonempty={k:sum(r[k]!='' for r in result) for k in result[0]},
            after_base_first_notice=sum(r['l3_base_notice_prior'] for r in result),
            after_october_cpi=sum(dt(r['l5_cpi_release_utc'])==clocks['cpi'] for r in result))
    assert qa['products']['calendar_event']['after_october_cpi']==3*599
    assert qa['products']['calendar_event']['after_base_first_notice']==3*(1439+1200)
    qa['caveat']='Strict timestamps for dated publications and archival snapshots. Retrospective fields, documentary counts and event labels are not live predictors.'
    used={name:set(v['nonempty']) for name,v in qa['products'].items()}
    used['chain_scope']=set(scope[0])
    assert set().union(*used.values())==set(DESCRIPTIONS)
    write(out/'fields.csv',[dict(field=k,tables='|'.join(t for t,cols in used.items() if k in cols),meaning=v)
                            for k,v in DESCRIPTIONS.items()])
    (out/'qa.json').write_text(json.dumps(qa,indent=2)+'\n',encoding='utf-8')
    print('Verified', {k:v['rows'] for k,v in qa['products'].items()})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',type=Path,default=Path('hub/dataset'))
    p.add_argument('--output',type=Path,default=Path('context_tables'))
    a=p.parse_args()
    build(a.dataset,a.output)
