# Trading after creation in a stratified sample of 210 tokens

[Completed three-chain 72-hour follow-up](../reproduce/token_age) · [Public observations](../hub/dataset/products/token_age.csv) · [Window totals](../hub/dataset/products/trading_summary.csv)

We retained the original draw and compared the first three 24-hour intervals. The earlier seven-day, 30-day and 60-day proposals below have different targets. The 72-hour results cannot establish those longer outcomes.

## Earlier prospective protocol

**Status: prospective protocol.** The released registry supplies the sampling frame. The pilot would establish which data route can link a launch to the first successful trade on an eligible curve or pool, including a documented negative when the entire search interval is observable. No pilot addresses, trades, coverage rates or cost estimates are reported here.

## Freeze the sample and clocks

1. Use the successful, chain-qualified token identifiers in the pinned registry. Group them by chain and UTC creation day over 8–14 October 2026. Process strata in (chain key, ISO date) lexical order. Within each stratum sort the canonical token IDs lexically. Using Python 3.12 `random.Random(20261231)` once at the beginning, call `sample(sorted_ids, 10)` for each of the 21 strata in order. Keep draw order. Ranks 1 and 2 in every stratum form the nested long-follow-up sample. Store the sampling seed, population sizes and selected IDs before querying either route.
2. Follow 70 tokens per chain (210 in total) from creation through 168 hours, right endpoint excluded. For the 42 nested tokens, search for activity during token-age day 30 and day 60, defined as hours [696,720) and [1416,1440) after creation. For a 30- or 60-day *cumulative* outcome extend the search over the whole preceding interval and identify the outcome accordingly. Use a common UTC data cutoff and record the exact finalized block or slot per chain. For the planned end-of-2026 snapshot, cap the observation at 1 January 2027 00:00 UTC exclusive. Mark immature horizons as right-censored.
3. Each main-sample token in a stratum of size N represents N/10 cohort tokens. A nested token represents N/2. Report equal-chain comparisons separately from cohort-weighted estimates. Known examples of multi-pool migrations can test the decoder in a separate challenge set.

## Verify the identity of each venue

| Platform | Native adjudication under the protocol version in force at creation |
| --- | --- |
| Pump.fun / Solana | Recover the mint and curve account from the successful creation transaction. Verify curve trades against finalized transactions and their outer/inner instruction locations. For an external market, follow a migration or pool-creation transaction, identify the destination program, pool and both mints, and record the first effective slot. |
| Clanker / Base | Match the creation receipt to the deployed token and factory version. For a Uniswap v4 venue, validate the initialization event, both assets, fee, tick spacing and hooks. Identify the pool by chain, manager and PoolId. Verify each swap in a successful receipt separately from liquidity modifications. |
| Four.meme V2 / BNB Smart Chain | Verify the token and manager in the successful creation receipt. Decode the version-specific on-curve purchase or sale. After migration, verify the external factory's pair or pool event, both assets and the first applicable block before reading swap logs. Store the actual quote token. |

Capture every supported venue in a token–venue table with its effective interval. Deduplicate an event by chain, transaction and log or instruction position. Require positive amounts exchanged on both sides, recording raw integer amounts and decimals; mere transfers, approvals, pool creation and liquidity provision are distinct. Preserve a verifiable purchase in the issuance transaction and identify issuer-linked orders where the evidence permits. A routed fill can have several swap legs. Store legs separately unless order-level reconstruction is supported.

## Compare the routes on identical evidence requirements

**Route A** scans versioned native program instructions or factory logs over bounded slots or blocks. **Route B** uses a historical index queried independently from the sampled addresses; candidates include a version-pinned EVM subgraph or Solana Substreams module, or an available historical DEX index with event keys. Record exact network, module version, earliest indexed block, supported venues and pagination. Freeze both outputs before adjudication. A current pool directory can suggest a candidate venue but cannot prove its historical absence.

For every sampled token, including agreements and empty returns, a reviewer independently retrieves the canonical range from another archive or an independently obtained finalized block/receipt source. Save range endpoints, request/page completion, program/factory scope, migration records and native event references. Record at least these verdicts:

| Verdict | Evidence |
| --- | --- |
| First trade verified in scope | A successful qualifying event and complete coverage between creation and that event for all declared venues. Use transaction and event order to break timing ties. |
| Trade verified; first unresolved | A qualifying swap is evidenced, but an earlier covered venue, interval or ordering remains unresolved. This supports a positive trade indicator only. |
| No trade in the covered window | Complete admissible creation, venue and migration history plus complete successful-event coverage through the observation endpoint yields zero qualifying swaps. State the venues and horizon. |
| Unknown or censored | A missing archive segment, truncated page, unsupported protocol, uncertain venue or incomplete observation horizon prevents adjudication. An empty index result alone belongs here. |

For day-30 or day-60 activity, repeat the venue-coverage check over the specified age day. Reuse the range and venue evidence when deriving the binary label; inactivity, archival failure and censoring retain separate states.

## Choose a route by chain and horizon

Review token identification, any-trade detection and exact first-event identification separately. For each stage report adjudicable tokens / all sampled tokens, precision among independently resolved reported positives, recall among independently confirmed positives, the unknown count, the number of false negatives and the number whose first event is wrong. Show disagreements and their native evidence. Include uncertainty by stratum and flag sparse positive denominators.

Log requests including retries, blocks or slots and bytes scanned, provider units and billed charges, compute and storage, reviewer hours at a stated rate and elapsed time. Record cold-cache and repeat-window costs separately. Report cost per 1,000 sampled and per 1,000 correctly resolved tokens. Allocate shared scans and subscriptions once, and keep setup costs separate from marginal refresh costs. Compare routes at a common coverage and correctness level; where precision, coverage and price trade off, report that tradeoff per chain. Claims about energy or emissions require direct resource measurements and documented conversion factors.
