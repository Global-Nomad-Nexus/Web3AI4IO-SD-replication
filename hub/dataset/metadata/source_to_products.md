# How 42 source tables support two panels and temporal networks

The five layers contain **33 tables**. Nine more document links to Polymarket. This guide covers the 15 core and 27 ecosystem tables at revision `379fa57b`. The [CSV crosswalk](source_to_products.csv) gives full record definitions, frequencies, access decisions and dataset paths.

| Research question | Product | Observation |
| --- | --- | --- |
| How do tokens evolve after entry? | [Token-age panel](../products/token_age.csv) · individual evolution | 210 tokens on three chains at 24, 48 and 72 hours, yielding 630 rows |
| How does issuance become concentrated? | [Temporal networks](../products/temporal_hours.csv) · collective organisation | 367,373 launches form 167,136 address–hour links, summarised across 504 platform–hours |
| How does entry change around news? | [Calendar-event panel](../products/calendar_event.csv) · environmental change | 12,240 platform–minutes around a Base notice and a shared US inflation release |

**D** marks a direct input to the product. **C** proposes an optional contextual join. **Q** identifies a quality or provenance check. **S** marks the separate historical study of 4,668 Solana tokens. A dash indicates no assigned use. A proposed join may require the reconstructed registry. Public series IDs and hourly summaries do not supply a token or address crosswalk.

**Access** follows the [rights register](rights_manifest.csv). The 19 linked tables include seven source files and twelve research derivatives. The remaining 23 entries document six withheld CSVs with recipes and seventeen with code and documentation only. All 42 have entries in the [catalogue](table_catalogue.csv) and [511-field dictionary](fields.csv). Preserve each source’s terms and attribution.

## L1 · Token information (6)

Count each creation once. The registry and creation-event files have identical contents. The three-chain trading pilot requires a separate follow-up of verified trades outside this inventory. Historical metadata checks cover a different Solana sample.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| `registry.csv` | Successful token creation | **D** Sample tokens and set age zero | **D** Group issuer roles by platform and UTC hour | **D** Count launches by platform and relative minute | Code only |
| `creation_events.csv` | Native creation event | **Q** Verify event key and position | **Q** Reconcile roles and event counts | **Q** Verify timestamp and execution status | Code only |
| `token_id_crosswalk.csv` | Historical token ↔ creation | **S** Link legacy keys to registry IDs | — | — | Code only |
| `token_metadata_status.csv` | Cohort token with collection status | **S** Separate unenrolled tokens from failed checks | — | — | Code only |
| `metadata_coverage.csv` | Token × scheduled checkpoint | **S** Track retrieval and parse failures | — | — | Code only |
| `metadata_observations.csv` | Token × checkpoint × parsed field | **S** Compare field presence and hashes | — | — | Code only |

## L2 · Token economics (9)

Attach only completed intervals at the relevant clock. A reference pair describes market conditions. A pool-level observation applies to that pool. Neither gives an execution price for a newly launched token.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| `solana/layer2/sol_usdt_binance_hourly.csv` | SOL/USDT × hour | **C** Match the last closed SOL bar | **C** Compare issuance with SOL volume | **C** Track closed SOL returns around events | Recipe only |
| `solana/layer2/raydium_pool_liquidity_daily.csv` | WSOL/USDC pool × day | **C** Attach prior pool liquidity | **C** Compare daily participation with liquidity | **C** Describe prior-day pool conditions | Code only |
| [`solana/layer2/rpc_transaction_counts_hourly.csv`](../data/ecosystem/solana/layer2/rpc_transaction_counts_hourly.csv) | Solana hour with estimates | **C** Attach prior network activity | **C** Compare role counts with chain activity | **C** Compare hourly activity with uncertainty | Included derivative |
| [`solana/layer2/rpc_hourly_sample_selection.csv`](../data/ecosystem/solana/layer2/rpc_hourly_sample_selection.csv) | Hour × sampled slot | **Q** Check slot inclusion probabilities | **Q** Verify block sampling by hour | **Q** Check event-window block coverage | Included derivative |
| [`solana/layer2/rpc_transaction_count_sample_blocks.csv`](../data/ecosystem/solana/layer2/rpc_transaction_count_sample_blocks.csv) | Sampled finalized block | **Q** Verify counts behind activity estimates | **Q** Check vote and failed transactions | **Q** Audit hourly estimates near notices | Included derivative |
| `base/layer2/eth_usdc_binance_hourly.csv` | ETH/USDC × hour | **C** Match the last closed ETH bar | **C** Compare issuance with ETH volume | **C** Track ETH returns near the Base notice | Recipe only |
| [`base/layer2/chain_metrics.csv`](../data/ecosystem/base/layer2/chain_metrics.csv) | Base metric × day | **C** Attach prior fees or transaction totals | **C** Compare daily issuers with chain use | **C** Check day-level background activity | Included source |
| `bsc/layer2/bnb_usdc_binance_hourly.csv` | BNB/USDC × hour | **C** Match the last closed BNB bar | **C** Compare issuance with BNB volume | **C** Track closed BNB returns around events | Recipe only |
| `bsc/layer2/bnb_usdc_price_metrics_hourly.csv` | BNB/USDC × calculation hour | **C** Attach available trailing volatility | **C** Group active hours by volatility | **C** Compare BNB returns around events | Recipe only |

## L3 · Social sentiment (3)

These reports describe public information. They do not measure individual sentiment. Preserve date-only precision. For the Base incident, `event_time_or_period` records the first notice at 13:48:04.839 UTC on 9 October 2026. The `published_at_utc` field dates the resolution update.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| [`solana/layer3/news_facts.csv`](../data/ecosystem/solana/layer3/news_facts.csv) | Solana report or announcement | **C** Flag reports available at entry | **C** Mark documented Solana news dates | **C** Screen for concurrent Solana news | Included derivative |
| [`base/layer3/news_facts.csv`](../data/ecosystem/base/layer3/news_facts.csv) | Base report or service update | **C** Check notice availability at entry | **C** Flag hours with Base notices | **D** Anchor the 9 October bridge notice | Included derivative |
| [`bsc/layer3/news_facts.csv`](../data/ecosystem/bsc/layer3/news_facts.csv) | BSC report or announcement | **C** Flag published BSC reports | **C** Mark BSC news dates | **C** Screen for concurrent BSC news | Included derivative |

## L4 · Applications (7)

Retain version and applicability. A document date alone cannot establish when a rule took effect. The two Pump.fun window files overlap with the same master. Count each fact once.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| [`solana/layer4/mechanism-facts.csv`](../data/ecosystem/solana/layer4/mechanism-facts.csv) | Pump.fun rule × version | **C** Interpret creation and migration rules | **C** Interpret the creator role | **C** Check applicable platform rules | Included derivative |
| [`solana/layer4/mechanism-facts-window-l2.csv`](../data/ecosystem/solana/layer4/mechanism-facts-window-l2.csv) | Pump.fun rule in market window | **C** Align documented rules with market days | **C** Group hours by verified rule scope | **C** Review rules in the market window | Included derivative |
| [`solana/layer4/mechanism-facts-window-l3.csv`](../data/ecosystem/solana/layer4/mechanism-facts-window-l3.csv) | Pump.fun rule in news window | **C** Link documented rules to dated reports | **C** Classify issuer hours by rule scope | **C** Check rules alongside public news | Included derivative |
| [`base/layer4/mechanism-facts.csv`](../data/ecosystem/base/layer4/mechanism-facts.csv) | Clanker rule × configuration | **C** Interpret pool and trading conditions | **C** Interpret tokenAdmin assignments | **C** Review Base rule scope near notices | Included derivative |
| `base/layer4/version_timeline.csv` | Documented Clanker revision | **Q** Check version evidence for a launch | **Q** Verify role definitions across versions | **Q** Audit concurrent documented changes | Recipe only |
| [`bsc/layer4/four_meme_mechanisms.csv`](../data/ecosystem/bsc/layer4/four_meme_mechanisms.csv) | Four.meme rule statement | **C** Identify applicable trading rules | **C** Interpret the factory creator role | **C** Check rules during the event window | Included derivative |
| [`bsc/layer4/four_meme_timeline.csv`](../data/ecosystem/bsc/layer4/four_meme_timeline.csv) | Dated Four.meme source | **Q** Check deployment evidence | **Q** Trace version-specific role evidence | **Q** Verify documentary chronology | Included derivative |

## L5 · Macroeconomic environment (8)

Shared tables count once across chains. Keep the economic reference date, first public release and vintage distinct. One archived snapshot cannot supply a time series.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| `shared/layer5/binance_spot_daily.csv` | Spot pair × day | **C** Attach a completed reference return | **C** Compare daily issuance with volume | **C** Compare broad daily price moves | Recipe only |
| [`shared/layer5/coinmetrics_assets_daily.csv`](../data/ecosystem/shared/layer5/coinmetrics_assets_daily.csv) | Reference asset × day | **C** Attach prior asset capitalisation | **C** Compare daily participation with volume | **C** Describe reference-asset market size | Included source |
| [`shared/layer5/coinspectrum_global.csv`](../data/ecosystem/shared/layer5/coinspectrum_global.csv) | One global market snapshot | **C** Describe market size at capture | — | — | Included source |
| [`shared/layer5/coinspectrum_assets.csv`](../data/ecosystem/shared/layer5/coinspectrum_assets.csv) | Asset × archived snapshot | **C** Describe reference assets at capture | — | — | Included source |
| [`shared/layer5/macro_observations.csv`](../data/ecosystem/shared/layer5/macro_observations.csv) | Series × reference date | **C** Match available macroeconomic vintage | **C** Group activity by published conditions | **C** Compare reference dates and vintages | Included source |
| [`shared/layer5/treasury_10y.csv`](../data/ecosystem/shared/layer5/treasury_10y.csv) | Treasury yield × business date | **C** Attach a known prior yield | **C** Group daily participation by yield | **C** Describe rates around event dates | Included source |
| [`shared/layer5/bls_initial_release.csv`](../data/ecosystem/shared/layer5/bls_initial_release.csv) | BLS series × reference month | **C** Identify releases public at entry | **C** Mark hours containing BLS releases | **D** Anchor the 14 October CPI release | Included source |
| `shared/layer5/crypto_global.csv` | Global crypto market × day | **C** Attach prior aggregate market size | **C** Compare daily issuers with market shares | **C** Check broad daily market moves | Code only |

## Polymarket linkage (9)

The 28 reviewed relationships cover 22 chain links, one platform link and five shared events. None establishes the identity of a launched token. Where several mappings match, define one outcome and resolution or aggregate before joining to avoid multiplying launch counts.

| Table | One row | Token-age panel | Temporal networks | Calendar-event panel | Access |
| --- | --- | --- | --- | --- | --- |
| `pm_candidate_catalogue.csv` | Search topic × candidate market | **Q** Audit candidate selection | **Q** Check chain search coverage | **Q** Audit event search coverage | Code only |
| `pm_markets.csv` | Market snapshot | **Q** Verify saved rules and validity | **Q** Check scope of platform links | **Q** Verify market opening and closure | Code only |
| `pm_outcomes.csv` | Native market outcome | **Q** Verify the mapped outcome key | **Q** Distinguish outcomes from issuer roles | **Q** Check the outcome definition | Code only |
| `pm_activity.csv` | Market × availability assessment | **Q** Check historical activity availability | — | **Q** Check history before interpreting gaps | Code only |
| `pm_mapping.csv` | Outcome × reviewed target | **C** Select relevant entry context | **C** Choose chain or platform mappings | **C** Select event links within validity | Code only |
| `pm_prices.csv` | Outcome × price interval | **C** Use an eligible pre-entry price | **C** Align closed price buckets to hours | **C** Follow one outcome around a release | Code only |
| `pm_match_status.csv` | Token × mapping assessment | **Q** Explain unmatched launches | **Q** Check matching coverage by platform | **Q** Check missing matches by window | Code only |
| `token_expectations_at_creation.csv` | Token × candidate outcome link | **C** Attach a valid creation-time expectation | **C** Summarise eligible links by issuer hour | **C** Compare launch-time expectations across windows | Code only |
| `context_daily.csv` | Chain × day × mapping | **C** Attach the applicable UTC day anchor | **C** Compare daily activity at a common anchor | **C** Benchmark days at 00:00 UTC | Code only |

## Joining records without changing the denominator

1. Keep one creation per chain-qualified token. Anchor age at creation and count a trade only with verified venue evidence. Keep the historical metadata checks separate from the 210-token trading sample.
2. Construct each network within a platform. Each address–hour edge counts that role’s launches. A role address alone cannot identify a beneficial owner.
3. Count launches in covered UTC minutes, including zeros. The bridge window spans 24 hours per side and the CPI window ten. The bridge notice arrived 4.839 seconds into minute zero. Omit or split that minute when strict ordering matters.
4. Preserve launches when context is missing. For a creation-time Polymarket match, check market and mapping validity, use a completed bucket strictly before creation and reject prices more than 24 hours old. Keep unmatched statuses. A shared release or chain affiliation alone cannot establish causal exposure.
