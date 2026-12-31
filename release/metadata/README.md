---
pretty_name: A five-layer data resource for token launches across three blockchain ecosystems
language:
- en
license: other
license_name: source-specific-terms
license_link: metadata/rights_manifest.csv
tags:
- croissant
- market-formation
- token-issuance
- reproducibility
configs:
- config_name: table-catalogue
  default: true
  data_files:
  - split: inventory
    path: metadata/table_catalogue.csv
- config_name: field-catalogue
  data_files:
  - split: inventory
    path: metadata/fields.csv
- config_name: ecosystem-solana-layer2-rpc-transaction-counts-hourly
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer2/rpc_transaction_counts_hourly.csv
- config_name: ecosystem-solana-layer2-rpc-hourly-sample-selection
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer2/rpc_hourly_sample_selection.csv
- config_name: ecosystem-solana-layer2-rpc-transaction-count-sample-blocks
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer2/rpc_transaction_count_sample_blocks.csv
- config_name: ecosystem-solana-layer3-news-facts
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer3/news_facts.csv
- config_name: ecosystem-solana-layer4-mechanism-facts
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer4/mechanism-facts.csv
- config_name: ecosystem-solana-layer4-mechanism-facts-window-l2
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer4/mechanism-facts-window-l2.csv
- config_name: ecosystem-solana-layer4-mechanism-facts-window-l3
  data_files:
  - split: observations
    path: data/ecosystem/solana/layer4/mechanism-facts-window-l3.csv
- config_name: ecosystem-shared-layer5-coinmetrics-assets-daily
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/coinmetrics_assets_daily.csv
- config_name: ecosystem-shared-layer5-coinspectrum-global
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/coinspectrum_global.csv
- config_name: ecosystem-shared-layer5-coinspectrum-assets
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/coinspectrum_assets.csv
- config_name: ecosystem-shared-layer5-macro-observations
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/macro_observations.csv
- config_name: ecosystem-shared-layer5-treasury-10y
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/treasury_10y.csv
- config_name: ecosystem-shared-layer5-bls-initial-release
  data_files:
  - split: observations
    path: data/ecosystem/shared/layer5/bls_initial_release.csv
- config_name: ecosystem-base-layer2-chain-metrics
  data_files:
  - split: observations
    path: data/ecosystem/base/layer2/chain_metrics.csv
- config_name: ecosystem-base-layer3-news-facts
  data_files:
  - split: observations
    path: data/ecosystem/base/layer3/news_facts.csv
- config_name: ecosystem-base-layer4-mechanism-facts
  data_files:
  - split: observations
    path: data/ecosystem/base/layer4/mechanism-facts.csv
- config_name: ecosystem-bsc-layer3-news-facts
  data_files:
  - split: observations
    path: data/ecosystem/bsc/layer3/news_facts.csv
- config_name: ecosystem-bsc-layer4-four-meme-mechanisms
  data_files:
  - split: observations
    path: data/ecosystem/bsc/layer4/four_meme_mechanisms.csv
- config_name: ecosystem-bsc-layer4-four-meme-timeline
  data_files:
  - split: observations
    path: data/ecosystem/bsc/layer4/four_meme_timeline.csv
---

# Token launches across three blockchain ecosystems

Which launches took place under comparable institutional and economic conditions? The study registers **367,373 successful creations** across Pump.fun on Solana, Clanker on Base and Four.meme V2 on BNB Smart Chain during 8–14 October 2026 UTC. Each token contributes once to that cohort, including tokens whose later trading is unknown. This card describes a local packaging candidate for the frozen study. The Croissant publication date, 1 January 2027, identifies the GitHub catalogue edition. The package itself is an offline review candidate with no new Hugging Face release date. The relative paths below resolve from the assembled package root. From the replication repository, run `python release/dry_run.py --out review-package` to build it without publishing.

The field catalogue gives each variable's observational cadence, unit, time window and range type. An example marked as a format is for interpreting the column. An observed example is tied to the stated source. Minute counts derived from creation times, hourly reference-asset prices and a monthly release have different denominators even when viewed over the same week.

## Study catalogue and review package

The full study contains 15 core and 27 ecosystem tables. The frozen sources have different end dates in October 2026, including different market-series, news and metadata follow-up windows. **31 December 2026 UTC is the target cutoff for a proposed ecosystem extension.** That later interval still needs acquisition, versioning and validation. It contributes no data rows to the present package. The five layers describe token identities and historical metadata, market and network activity, selected public news, documented platform rules and shared financial and macroeconomic series. Nine core tables provide prediction-market context or linkage. The dimensions differ across layers: a creation, a rule statement, a sampled block and a release of economic information describe different units. News records are attributed observations of selected public information. Sentiment, individual exposure and motives remain unobserved.

The **42-row catalogue** gives every study table's observation unit, source row count, key, canonical hash and packaging decision. The **511-row dictionary** gives the original column names, read types and missing-value conventions. This candidate includes **19** approved canonical study CSVs and withholds the remaining **23** canonical files. A documented source table can contribute a catalogue row and field definitions even when its data rows are excluded. Counts in the paper refer to study populations. The source registry and its creation-events alias describe the same population. Select counts from one of these views only. [Table catalogue](metadata/table_catalogue.csv) · [Field dictionary](metadata/fields.csv) · [Decisions, terms and attribution](metadata/rights_manifest.csv) · [Source-specific notices](metadata/rights_review.md)

The card defines one configuration for each admitted table and two for descriptive metadata. The split names distinguish observations and inventory rows. They carry no training, testing or evaluation assignment. To explore the package after an authorised build, open the two catalogue CSVs or run the following from the package root. The code resolves a real admitted file through the same catalogue used by the release workflow.

```python
from pathlib import Path
import csv

root = Path(".")
with (root / "metadata/table_catalogue.csv").open(newline="", encoding="utf-8") as f:
    tables = list(csv.DictReader(f))
assert len(tables) == 42
for table in tables:
    if table["allow_canonical_csv"] == "yes":
        with (root / table["package_path"]).open(newline="", encoding="utf-8-sig") as f:
            sample = next(csv.DictReader(f))
        print(table["path"], table["record_unit"], list(sample))
```

## Collection, inference and measurement

Researchers verified successful creations against chain-specific native evidence and used UTC for cross-platform comparisons. A historical subset follows metadata retrieval at four checkpoints for 4,668 Solana tokens. Source-side observations cover 18,672 planned checkpoints. Failed requests and missing field values retain different meanings. The ecosystem component preserves native series units, source windows and versions. Human curation identifies rule statements, documented announcements and the scope of contextual connections. The resource contains structured records, original textual summaries and time series; external image references do not constitute released images.

Start a launch comparison at creation. Define prediction features using information already public at the anchor. A September CPI observation first published on 14 October was unavailable before that release. A 9 October Base announcement concerned withdrawal through the affected bridge. Applicability to a service needs separate evidence from availability of the public text. Actual trade, quote and venue histories would be needed for token-level first trades, persistence, execution cost, risk or causal effects. Reuse designs and pedagogical policy diagrams contain no observed intervention effects or trained-policy returns. [Manuscript](https://github.com/sunshineluyao/WEB3AI4IO-SD-paper/tree/21c1f33dd18b15df22b2139ca3651f330f429705) · [Independent study replication](https://github.com/sunshineluyao/Web3AI4IO-SD-replication/tree/e82adf2c622ea1308e0b1fda70f44da5e839d88d)

## Quality, bias and responsible reuse

Independent reconstruction matched row counts for all 42 reference tables. Forty matched byte for byte. The Solana hourly RPC estimates passed the original numerical tolerance. One hourly BNB/USDC log return differed in the last digit and failed that table's exact criterion. The source includes a frozen-input and alias distinction: eight core tables were computed, one is an alias and six market inputs were preserved. The four original figure panels matched 74 independently calculated quantities. The published receipt describes these checks separately from the current rights and packaging checks. [Audit records](https://github.com/sunshineluyao/Web3AI4IO-SD-replication/tree/e82adf2c622ea1308e0b1fda70f44da5e839d88d/validation)

Each chain contributes one selected protocol. Coverage differs by provider, text collection and protocol version. A role address can appear in many records and can identify a shared administrator. Treat wallet-level observations, participant behaviour and ownership as distinct. Do not attribute personal characteristics to an address or attempt to identify individuals. The CARE principles address collective benefit and Indigenous authority to control, responsibility and ethics. Establish the appropriate governance relationships and permissions before extensions involving Indigenous or community-governed information. The project claims no community endorsement or certification. Permitted secondary research still requires attention to distributional effects, privacy and the purpose of reuse. [Responsible AI metadata](rai_metadata.json) · [CARE principles](https://www.gida-global.org/careprinciples)

## Licensing, provenance and maintenance

Read the per-file source credits and conditions before reuse. `direct` permits the reviewed canonical CSV under its recorded terms. `derived_only` limits redistribution to the reviewed derived scope and conditions. `code_only` permits a code or metadata route within the record's restrictions. The exact file-level packaging flag and SHA-256 govern admission of each CSV. Source materials such as third-party articles, raw responses and media have their own terms. The replication repository's software licence applies to its software. Unresolved grants are documented alongside the evidence required to revisit them.

The release workflow builds the package from fixed source revision `379fa57b`, checks allowed CSV hashes and rows, and validates field and configuration mappings. New event weeks and changes in protocol scope require new versions and renewed source review. The catalogue and fixed source revisions support FAIR discovery and reuse without removing access conditions. Direct corrections or requests for attribution and access review to the replication repository's issue tracker. Cite the manuscript by Shilin Ou, Yutian Wang, Luyao Zhang, Xuewen Yu, Lingfang Li and Lin William Cong, and include the study revision and relevant original source credits. [Frozen study](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/tree/379fa57b7a29d1a69693ab3b8d17f3943933acb8) · [Croissant metadata](croissant.json) · [Replication repository](https://github.com/sunshineluyao/Web3AI4IO-SD-replication)
