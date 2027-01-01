# How to interpret the measurements

[Back to the reading guide](../README.md) · [Seven stages](WORKFLOW.md) · [Source fields](../release/variable_dictionary.csv) · [Network results](../gallery/current/comparison.csv)

Start with the unit of observation. A protocol address can be a shared service. Repeated observations of the same announcement do not increase the number of independent events. References give the intellectual context or the data source. The operational definitions below specify our own denominators and windows.

[When was a launch observable?](#time) · [Who contributes and who returns?](#entry) · [How broad and how deep is the recurring group?](#graph) · [What conditions surrounded a launch?](#context) · [What can a reader validate?](#check)

<a id="time"></a>

## When was a launch observable?

The act of entry, the first retrieval and the arrival of news are distinct observations. Use the registry for the first, the historical Pump.fun subset for the second and a dated source for the third. 

| Measure | Field and reference | Definition and calculation | Interpretation and use |
|---|---|---|---|
| **Successful launches** | Computer science and economics · [Szwajcok 2026](https://doi.org/10.1145/3830454.3846641) | $N_{pt}=\sum_i 1\{p_i=p, t_i\in t\}$ over distinct successful events. Count per platform and UTC interval. | Measures attempted market formation. Retain a token even when its description or later history is unavailable. |
| **Launch share** | Economics · [Mayer 2024](https://doi.org/10.1186/s40854-023-00600-4) | $N_{pt}/\sum_q N_{qt}$. Fraction of launches across the three observed platforms. | Compares relative activity in the same window. A market share for all issuance would require a wider universe. |
| **Metadata coverage** | Information science · [Glavic 2021](https://doi.org/10.1561/1900000068) | $\vert L\vert /N_p$ for linked tokens $L$. Among $L$, count tokens with at least one valid response and divide by $\vert L\vert $. | Separates historical enrolment from retrieval. All 4,668 link to the registry and 4,210 have a usable response. |
| **Token age and schedule** | Computer science · [Klump 2021](https://doi.org/10.5334/dsj-2021-012) | $a_{ij}=t^{\rm end}_{ij}-t_i$ and $s_{ij}=t^{\rm due}_{ij}-t_i$ in seconds. Report the median $a$ across all checks at each checkpoint. | Separates age at completion from the scheduled age. The initial check follows decoding. Check failures still have completion times. |
| **Retrieval status** | Computer science · ISO/IEC 2008 | $n_{js}/n_j$ for each status $s$ among scheduled checks at $j$. Usable by $u$ seconds requires success and $a_{ij}\leq u$. | Measures what a reader could retrieve. The denominator includes failed requests and failed parsing or evidence checks. |
| **Field presence** | Information science · ISO/IEC 2008 | $F_{ij}=\sum_{f=1}^{8}1\{f\text{ present}\}$ on a valid response. Field coverage uses the valid records at that check. | Counts declared attributes. Code a failed request as unknown. A missing website in a valid record is a field absence. |
| **Event time and count** | Economics · [Nakamura 2018](https://doi.org/10.1093/qje/qjy004) | $m_i=\lfloor(t_i-t_0)/60\rfloor$ in minutes. Count events in each half-open minute. $t_0$ starts the UTC minute of publication. | The bridge window runs from $-1{,}440$ to $+1{,}439$. The inflation window runs from $-600$ to $+599$. The first minute can straddle publication. |
| **Empty intervals** | Data science · [Holme 2012](https://doi.org/10.1016/j.physrep.2012.03.001) | $100\sum_b1\{N_b=0\}/B$ for $B$ complete bins at a chosen width. Also report $\max_b N_b$. | Choose a useful time resolution. Preserve confirmed zeros. Uncovered bins are unknown. Shorter intervals need not yield more information. |
| **Public eligibility** | Information governance · [Akhtar 2024](https://doi.org/10.52202/079017-2610) | $1\{u_j\le t_i\}1\{i\in S_j\}$ for first public time $u_j$ and applicable scope $S_j$, respecting the version in force. | Use precise publication times to prevent look-ahead. Unknown dates or scope leave eligibility unresolved. Availability does not establish attention. |

For example, 2,914 of the 4,668 initial checks yielded usable data by age 60 seconds. Dividing by 4,197 successful checks instead would answer how quickly the successful checks finished. It would remove the failures that matter to a reader seeking information.

<a id="entry"></a>

## Who contributes and who returns?

For a platform and window let $n_i$ count launches by active address $i$, $N=\sum_i n_i$, $m$ count addresses and $p_i=n_i/N$. Let $A_d$ contain addresses active on UTC date $d$. Each statistic uses addresses in their recorded platform role.

| Measure | Field and reference | Definition and calculation | Interpretation and use |
|---|---|---|---|
| **Intensity and single entry** | Behavioural science · [Warncke-Wang 2023](https://doi.org/10.1145/3610071) | Compute $n_i$ and tabulate $f_j=\sum_i1\{n_i=j\}$. The fraction issuing once is $f_1/m$. | Separates one launch from one active date. Multiple launches on a single date count as repeat issuance within that date. |
| **Leader and top share** | Economics · [Zhang 2022](https://doi.org/10.48550/arXiv.2205.04256) | Sort counts in descending order. The leading share is $n_{[1]}/N$. Sum the first $\lceil m/100\rceil$ counts and divide by $N$ for the top 1%. | Compares the output of the most active addresses. Select the ranking window before measuring the shares. Rounding matters for small groups. |
| **Herfindahl index** | Industrial organisation · [Mayer 2024](https://doi.org/10.1186/s40854-023-00600-4) | $H=\sum_i p_i^2$. Report $H$ or $10^4 H$ points. For platform concentration substitute the three platform shares. | Chance two draws with replacement share a category. Address concentration within a platform and concentration across platforms use different categories. |
| **Effective number** | Economics · [Zhang 2022](https://doi.org/10.48550/arXiv.2205.04256) | $1/H$ for a nonempty sample on the fraction scale. Units are equal-sized contributors. | The number of equally active addresses producing the same concentration. It can be much smaller than the observed count. |
| **Shannon entropy** | Information theory · [Yan 2025](https://doi.org/10.1038/s41597-025-04623-7) | $E=-\sum_i p_i\log_2 p_i$ in bits. Divide by $\log_2 m$ for evenness when $m>1$. | Compares how evenly activity is distributed among active addresses. At $m=1$ normalised entropy is undefined. |
| **Gini coefficient** | Economics · [Yan 2025](https://doi.org/10.1038/s41597-025-04623-7) | Sort counts increasingly. $G=\sum_{i=1}^{m}(2i-m-1)n_{(i)}/(mN)$. Unitless. | Measures inequality of launch counts among active addresses. Inactive wallets are outside the population. |
| **Strict majority count** | Decentralisation · [Zhang 2022](https://doi.org/10.48550/arXiv.2205.04256) | $K=\min\{j:\sum_{i\le j}n_{[i]}>N/2\}$. Keep cumulative counts at $K-1$ and $K$. | A Nakamoto-style threshold for issuance. Exactly half falls short. The threshold describes output rather than voting rights. |
| **Active dates** | Behavioural science · [Warncke-Wang 2023](https://doi.org/10.1145/3610071) | $b_{id}=1\{i\in A_d\}$, $D_i=\sum_d b_{id}$. Group seven-bit patterns. Report counts and shares at $1$, $\ge2$ and $7$ days. | Distinguishes a burst from activity across dates. Later entrants have less opportunity to return within the week. |
| **Adjacent overlap** | Network science · [Holme 2012](https://doi.org/10.1016/j.physrep.2012.03.001) | $J_d=\vert A_d\cap A_{d+1}\vert /\vert A_d\cup A_{d+1}\vert $. Average the six daily ratios, weighting each pair equally. | Measures continuity across neighbouring dates. A different set of addresses may produce the same daily overlap. An empty union is undefined. |
| **Persistent output** | Economics and behaviour · [Ao 2026](https://arxiv.org/abs/2206.08401v6) | $P=\sum_{i:D_i=7}n_i/N$. Sum all launches by addresses active on every date. | Weights recurrence by the volume it contributes. On Clanker three such addresses contributed 880 of 1,535 launches. |

The distinction between an address and a person matters for all these measures. A service may issue for multiple users. An individual may use several addresses. None of the indices estimates beneficial ownership, collusion or a legal threshold of market power.

<a id="graph"></a>

## How broad and how deep is the recurring group?

On one platform let $A$ be the addresses active during the week and $B$ its occupied time bins. An edge means that an address issued in a bin. This is a bipartite network because every edge joins nodes of different types. Repeated launches in a bin add volume without adding edges.

| Measure | Field and reference | Definition and calculation | Interpretation and use |
|---|---|---|---|
| **Incidence and degree** | Network science · [Goh 2007](https://doi.org/10.1073/pnas.0701361104) | $x_{ib}=1\{n_{ib}>0\}$, $d_i=\sum_b x_{ib}$ and $d_b=\sum_i x_{ib}$. The sum on either side counts edges. | An address degree counts occupied bins. A bin degree counts active addresses. Neither measures trading between them. |
| **Core and coreness** | Network science · [Seidman 1983](https://doi.org/10.1016/0378-8733(83)90028-X) | Remove vertices of degree below $k$ until none remain below it. Call the surviving graph $G_k$. For node $v$, $c_v=\max\{k:v\in G_k\}$. | Each surviving address has at least $k$ surviving neighbours and each surviving time bin does too. Disconnected groups may qualify. |
| **Maximum depth** | Network science · [Alvarez-Hamelin 2005](https://papers.nips.cc/paper_files/paper/2005/hash/b19aa25ff58940d974234b48391b9549-Abstract.html) | $k_*=\max\{k:G_k\ne\emptyset\}$. Report counts of addresses, bins and edges in $G_{k_*}$. | Describes the most demanding common threshold supported by this graph. The next threshold must give an empty graph. |
| **Relative core size** | Network science · [Dorogovtsev 2006](https://doi.org/10.1103/PhysRevLett.96.040601) | $M_A(k)=\vert A\cap V(G_k)\vert /\vert A\vert $. Report $M_A(2)$ and $M_A(k_*)$ as percentages. | Use the first for common eligibility and the second for the breadth of each platform's own deepest group. The latter thresholds can differ. |
| **Core output and activity** | Network science and economics · [Ao 2026](https://arxiv.org/abs/2206.08401v6) | For weekly members $W$, compute $\vert W\cap A_d\vert $ and $\sum_{i\in W}n_{id}/N_d$. For the week replace daily counts with weekly totals. | Counts all launches by members, including hours outside the retained graph. A leader is in the core if its selected address belongs to $W$. |
| **Daily turnover** | Temporal networks · [Holme 2012](https://doi.org/10.1016/j.physrep.2012.03.001) | Recompute $W_d$ from that date alone. Count $\vert W_d\cap W_{d-1}\vert $. Compare member counts and daily $k_*$. | Distinguishes the return of the same addresses from replacement at a new threshold. The first day has no previous comparison. |
| **Resolution sensitivity** | Temporal networks · [Mucha 2010](https://doi.org/10.1126/science.1184819) | For width $w$, report $\vert W_w\cap W_{60}\vert $ and the same count divided by $\vert W_w\cup W_{60}\vert $. | Compares membership at 30 and 120 minutes with the hourly choice. Start bins at UTC midnight and use the full week. |
| **Relative depth** | Network science · [Colizza 2006](https://doi.org/10.1038/nphys209) | $R=k_* / \bar{k}^{\,*}$, where $\bar{k}^{\,*}=\sum_{b=1}^{99} k_{*,b}/99$. Report the reference minimum and maximum as well. | Compares depth with the mean in rewired networks at the same resolution. Values above one denote greater depth than that mean. No significance threshold is implied. |
| **Swap diagnostics** | Computational science · [Gionis 2007](https://doi.org/10.1145/1297332.1297338) | Record accepted swaps, proposed swaps per edge and core size at 5 and 20 proposals per edge. Reject duplicate edges. | Each accepted swap preserves both degree sequences. The two checkpoints share runs. They assess stability without proving uniform mixing. |

Relative core size comes from network science. Restricting its denominator to addresses keeps hours out of a count of participants. The depth ratio adapts the use of a degree-preserving reference for another statistic. It is a descriptive benchmark specific to the network and clock defined here.

### Three widths and two references

Shares are percentages of active addresses or weekly launches. Ratios use 99 draws at 20 proposals per edge. The second reference also preserves each address’s number of occupied bins per date.

|Platform|Minutes|2-core share|Maximum k|Deepest share|Launch share|Weekly ratio|Within-day ratio|
|---|---:|---:|---:|---:|---:|---:|---:|
| Pump.fun | 30 | 13.46% | 39 | 0.25% | 21.5% | 0.927 | 0.927 |
| Clanker | 30 | 32.00% | 3 | 5.45% | 67.8% | 1.000 | 1.000 |
| Four.meme | 30 | 74.61% | 29 | 3.16% | 17.5% | 1.381 | 1.246 |
| Pump.fun | 60 | 12.38% | 38 | 0.20% | 16.7% | 0.916 | 0.912 |
| Clanker | 60 | 33.09% | 3 | 13.82% | 78.0% | 0.900 | 0.914 |
| Four.meme | 60 | 74.03% | 29 | 3.16% | 17.5% | 1.260 | 1.080 |
| Pump.fun | 120 | 11.36% | 33 | 0.13% | 12.0% | 0.933 | 0.929 |
| Clanker | 120 | 31.27% | 4 | 8.36% | 71.8% | 1.000 | 1.000 |
| Four.meme | 120 | 73.29% | 24 | 2.87% | 12.7% | 1.003 | 0.949 |

<a id="context"></a>

## What conditions surrounded a launch?

The variables below describe the environment surrounding a creation. A reference price belongs to the chain's reference asset. A fee in a rule is a published term. A price in a prediction market belongs to a particular outcome. Each requires its own denominator and clock.

| Measure | Field and reference | Definition and calculation | Interpretation and use |
|---|---|---|---|
| **Rule and fee disclosure** | Economics and computing · [Li 2020](https://doi.org/10.1111/1756-2171.12346) | Count distinct eligible rule statements in a version. Divide those coded as mentioning fees by the total for that corpus. | Compares the content of disclosures. Counts are 25 of 70, 15 of 29 and 4 of 22. No transaction price or fee paid follows from a mention. |
| **Reports and notices** | Behavioural science · [Voskobojnikov 2021](https://doi.org/10.1145/3411764.3445407) | Count distinct source records by publication window and target. Retain the effective period separately when known. | Identifies potential information exposure. The archive contains dated reports and announcements. It has no individual reader responses. |
| **Outcome links** | Finance · [Wolfers 2006](https://doi.org/10.3386/w12200) | For mapping $j$ and chain $p$, let $a_{jp}=1$ if applicable. $\sum_{jp}a_{jp}$ counts chain links. Count each mapping once for the distinct total. | 28 mappings yield 38 links. Five shared outcomes contribute 15 links. Repeating an outcome by chain does not create independent observations. |
| **Outcome prices** | Finance · Polymarket n.d. | Use the provider's outcome price in its recorded bucket, preserving the market, contract side, timestamp and availability flag. | A market quotation offers a context for studying expectations. A probability interpretation needs assumptions on trading and incentives. |
| **Hourly return** | Finance · Binance n.d. | $r_h=\ln(P_h/P_{h-1})$ for positive, consecutive hourly closes in one pair. Unitless. | Separates a change in price from its level. Leave missing lags unavailable. Preserve the quote currency. |
| **Volatility** | Finance · [Andersen 2001](https://doi.org/10.1016/S0304-405X(01)00055-1) | Daily realised volatility in percent is $100\sqrt{\sum_{h\in d} r_h^2}$. For the BNB trailing series use $\sqrt{\sum_{j=1}^{24}(r_j-\bar r)^2/23}$. | The first measures variation over a UTC day. The second is a rolling sample deviation in log units. Neither is annualised or specific to a newly issued token. |
| **Liquidity and activity** | Finance and computing · growthepie n.d. | Take the dated USD liquidity of the specified pool, Base daily fee observation and daily transaction count in their provider units. | Use the series at their recorded frequency. A single pool cannot measure liquidity accessible across all venues. |
| **Network activity estimate** | Computer science · Solana n.d. | For $N_h$ eligible blocks, sample $n_h=50$. Estimate $T_h=N_h\bar y_h$ separately for total, failed and successful transactions. | Scales the sampled mean count to an hour. The finite-population standard error is $N_h s_h\sqrt{(1-n_h/N_h)/n_h}$. |
| **Common economic signals** | Economics · [U.S. Bureau of Labor Statistics 2026](https://www.bls.gov/news.release/archives/cpi_10142026.htm) | For each applicable series retain its last eligible vintage at the launch time and its reference period. Use the provider unit. | Do not treat a September reference period as a September release. If vintage information is unavailable, flag the observation for retrospective use only. |

A common observation can apply to many launches. Repeatedly attaching one inflation release to individual launches changes neither the number of independent releases nor their publication dates. A news record cannot identify the individuals who read it.

<a id="check"></a>

## What can a reader validate?

The validation sample has ten draws per platform and date. It covers 210 launches, with two per stratum selected for longer follow-up. The reported fractions describe this sample. To estimate a population share, weight each sampled observation by the size of its stratum divided by its sample count.

| Measure | Field and reference | Definition and calculation | Interpretation and use |
|---|---|---|---|
| **Venue coverage** | Computer science · [Szwajcok 2026](https://doi.org/10.1145/3830454.3846641) | Divide launches with a verified curve or external pool by sampled launches. Count verified migrations separately. | All 210 launches link to initial venues. Follow each migration to a new interval. An unmatched venue leaves exposure unresolved. |
| **Trade at creation** | Finance and computing · [Werner 2022](https://doi.org/10.1145/3558535.3559780) | Set $Y_i=1$ for a verified exchange in the successful creation transaction, otherwise zero after full receipt inspection. Report $\sum_iY_i/n$. | 151 of 210 had a qualifying exchange. This flag concerns one transaction only. Native ordering separates a later exchange in the same block. |
| **Follow-up evidence** | Finance · [Glavic 2021](https://doi.org/10.1561/1900000068) | Count tokens with at least one verified swap by horizon $h$ once. Divide by all sampled tokens for a lower bound. Track complete and incomplete searches separately. | At least 163 traded within seven days. At day 30 the 14 Pump.fun checks cover stated venues. The 28 Base and BSC checks are unresolved. |
| **Forecast check** | Data science · [Warncke-Wang 2023](https://doi.org/10.1145/3610071) | Forecast each later platform rate by $\hat p=\sum_{\mathrm{early}}Y_i/40$. Compare with $\sum_{\mathrm{late}}Y_i/30$. | Uses 8–11 October for estimation and 12–14 for checking. It forecasts a rate in the pilot, without identifying individual successes. |
| **Indexed event path** | Economics · [Arkhangelsky 2021](https://doi.org/10.1257/aer.20190159) | For each platform divide each six-hour count by the mean of its four pre-notice counts and multiply by 100. | Visualises timing relative to a baseline. Pool outcomes, exposure histories and credible controls are needed for a causal comparison. |
| **External agreement** | Data quality · Pumpdata.fun 2026 | Subtract the published daily total from the registry count. For selected deployments compare both address and date. | Daily gaps can mask offsetting errors. Ten public Clanker pages allow record checks with unknown selection probabilities. |
| **Reference price gap** | Finance · CoinMarketCap 2026 | $10^4\vert B_{a/q}/(C_a/C_q)-1\vert $ basis points, where $B$ is the final hourly close and $C$ denotes USD snapshot prices. | Checks 21 pair-days using matched quotes. Median absolute gap is 2.87 basis points. Different price sources can have different aggregation rules. |
| **Reconstruction** | Data quality · ISO/IEC 2008 | Count equal file digests, bounded numerical differences and exact failures separately. For original plots compare values to within 0.01 PDF point. | 40 exact files, one within tolerance, one exact mismatch. All 74 original plotted values agree. Fixed inputs limit the independence of a match. |
| **Collection and reuse cost** | Computational science · [Wilkinson 2016](https://doi.org/10.1038/sdata.2016.18) | Sum HTTP attempts, contained requests and body bytes separately. Record charges and elapsed time independently. | The pilot used 355 attempts, 600 requests and 5,380,574 received bytes. Cached comparisons need zero new chain calls. Request totals do not measure emissions. |

The available measures end where evidence runs out. Cohort-wide time to first trade, persistence on day 30, trading costs by order size and losses require further coverage. The causal and policy examples describe future designs. The data supply neither a treatment effect nor an optimal fee.
