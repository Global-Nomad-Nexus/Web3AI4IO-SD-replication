# Web3AI4IO paper edition

[Public dataset](https://huggingface.co/datasets/global-nomad-nexus/web3ai4io-sd) · [3D Explorer](https://huggingface.co/spaces/global-nomad-nexus/web3ai4io-explorer) · [Load in Python](#load-the-public-dataset) · [Release manifest](publish-manifest.json) · [Source register](dataset/metadata/rights_manifest.csv) · [Validation code](publish.py)

**How might programmable rules shape market entry, structure and dynamics?** To explore this question, start with Figure 4. The same market can look active at creation and quiet a day later. A high share of returning issuers can coincide with a low share of launches by regular issuers. The explorer lets readers change the measure and examine why the answer changes.

[Trace all 42 tables by product](dataset/metadata/source_to_products.md) · [Context and expectations](../reproduce/context) · [Rebuild the Figure 6 analyses](../gallery/figure6)

## One dataset with five routes

Keep each record in one place. The catalogue connects 42 logical tables, including aliases, to 511 source fields. Nineteen source files, thirteen derived or illustrative tables and five inventories make up the 37 selectable configurations. These totals measure different things. A change in the number of configurations does not change the cohort.

| Route | Entry point | Rationale |
|---|---|---|
| Five layers | [Catalogue](dataset/metadata/table_catalogue.csv) and [fields](dataset/metadata/fields.csv) | Trace token information, token economics, reports and announcements, application rules and macroeconomic data to the time and scope of their source. Linkage records are counted once. |
| Two panels and temporal networks | [Product dictionary](dataset/metadata/product_dictionary.csv) | Fix age to study individual evolution, fix platform and address role to study collective organisation, or fix public time to study environmental change. |
| Five disciplines | [12 measurement examples](dataset/examples/disciplines.csv) | A question, denominator, unit and limit accompany every disciplinary measure. |
| Five modes of inquiry | [19 case records](dataset/examples/inquiry.csv) | Distinguish observable outcomes from explanatory hypotheses, forecast checks, causal designs and decision parameters. The absent policy ceiling remains blank. |
| Three blockchains | [Chain index](dataset/metadata/chain_index.csv) | Select Solana, Base or BNB Smart Chain and add the shared series once. This avoids triple counting macroeconomic observations. |

### From source to result

1. **Measurement.** Start at each successful issuance, match its native roles and times, and keep the timing of public information separate from its reference period. Counts of launches, issuers and tokens with trades answer different questions.
2. **Reproduction.** The [offline checks](../reproduce/token_age) rebuild Figure 4 from small CSVs. The [full route](../reproduce/REBUILD.md) starts from authorised inputs. It preserves the network topology locally and checks the event windows minute by minute.
3. **Governance.** The [rights review](dataset/metadata/rights_review.md) explains eligibility by file. Seven eligible files contain source data and twelve contain the team's derived records. Twenty-three remain documented with instructions. The [product dictionary](dataset/metadata/product_dictionary.csv) describes the additional disclosure limits applied to ten new outputs.

The public repository contains the distribution files. The personal Hub destinations are for testing. Keep provider responses, original metadata payloads, lookup keys, address histories, the by-token evidence archive and the manuscript out of this repository.

## Load the public dataset

Open the [organisation dataset](https://huggingface.co/datasets/global-nomad-nexus/web3ai4io-sd) to browse 37 configurations. With the Python `datasets` package installed, this example checks the three principal products. Select a dataset revision with `revision=` in `load_dataset` when reproducing a specific analysis.

~~~python
from datasets import load_dataset

repo = "global-nomad-nexus/web3ai4io-sd"
age = load_dataset(repo, "token-age", split="observations")
network = load_dataset(repo, "temporal-networks", split="observations")
events = load_dataset(repo, "calendar-event", split="observations")
assert len(age) == 630
assert len(network) == 504 and sum(network["edges"]) == 167136
assert len(events) == 12240
~~~

The 630 rows follow 210 sampled tokens at three ages. The network file reports hourly aggregates across all three platforms. The event file counts launches by platform and minute. See the [field dictionary](dataset/metadata/fields.csv) and [citation instructions](../README.md#cite).

## Verification and data stewardship

| Framework | Evidence supplied | Remaining decision |
|---|---|---|
| [Croissant](https://docs.mlcommons.org/croissant/docs/croissant-spec.html) | [Croissant 1.1 JSON-LD](dataset/croissant.json) describes 37 distributions, record sets, fields, data types, column mappings and digests. The [responsible AI notes](dataset/metadata/rai.json) document provenance, missingness, bias, social impact and uses. | Check the hosted files and the Hub-generated metadata separately after each deployment. The hand-authored file is the study record. |
| [FAIR](https://www.go-fair.org/fair-principles/) | **Findable** through named configurations and catalogue keys. **Accessible** through documented paths and access conditions. **Interoperable** through CSV, JSON-LD, explicit units, identifiers and UTC. **Reusable** through licences by source, versions, checksums, scripts and examples. | Confirm public access independently, register a persistent identifier for the exact eligible release and retain the metadata if a file is withdrawn. |
| [CARE](https://doi.org/10.5334/dsj-2020-043) | CARE concerns Indigenous data governance. The study cannot infer Indigenous identity or authority from chain addresses. Public teaching materials support shared learning. The project minimises linkage, documents risks and provides a correction route. | No claim of CARE certification, community consent or delegated authority is made. If an extension concerns Indigenous peoples or community-governed records, engage the appropriate authorities on collective benefit, authority to control, responsibility and ethics before use. |

[Report a problem](https://huggingface.co/datasets/global-nomad-nexus/web3ai4io-sd/discussions) with the configuration, version and affected field. Omit identifying records and credentials. For sensitive concerns, use the corresponding author's institutional contact in the paper.

## Six figures as a teaching sequence

Download [space/index.html](space/index.html) and open it locally, or open the [public teaching Space](https://huggingface.co/spaces/global-nomad-nexus/web3ai4io-explorer). The bilingual replay shows hourly counts on three independently scaled ridges. Select an hour to read the exact values. Compare **Launches** with **Issuing addresses** at the same hour. Select any of the six figures, then choose **3D & data** to rotate a related comparison, switch to 2D and download its full table of plotted series.

| Figure | Visual method | Classroom question |
|---|---|---|
| 1 | Animated issuance routes | Which mechanism opens a market at creation? |
| 2 | Price curve and daily launch profiles | How does the marginal price change as the reserve falls? |
| 3 | Payment network and venue dot plot | What evidence distinguishes an exchange from a transfer? |
| 4 | Token flows, hourly profiles, participation rings and event comparisons | How do the unit of observation and the baseline affect the answer? |
| 5 | Retrieval mosaic, concentration rings, return matrix, volatility traces and grouped network | What does each discipline count, and what is its denominator? |
| 6 | Coverage timeline, rule word cloud, Polymarket flows, autocorrelations, event contrasts and Pareto frontier | Which results are observations, which are diagnostics and which depend on a policy scenario? |

The site embeds aggregates at build time. The network view pools activity by number of active days and core membership. It omits addresses and individual activity sequences. The calculation of core membership uses the original address–hour graph. Figures 1 and 3 include schematic paths. Figure 2 uses a fee-free illustrative model. Use the [organisation dataset](https://huggingface.co/datasets/global-nomad-nexus/web3ai4io-sd) for public access. No credential runs in the browser.

## Rebuild and validate

From the checkout root, use Python 3.12 in an isolated environment. The first two commands need only the standard library.

~~~bash
python3 reproduce/token_age/summarize.py
python3 hub/explorer-source/make.py
python3 -m pip install PyYAML==6.0.3 mlcroissant==1.1.1
python3 -I hub/publish.py --check
python3 hub/validate_croissant.py
python3 -m pip install datasets==5.2.0
HF_HUB_OFFLINE=1 python3 hub/validate_datasets.py
~~~

Both readers were tested against all 37 configurations. The 52,660 CSV records include inventories, examples and observations at different resolutions, so this total measures file coverage only.

The optional `python3 hub/explorer-source/six_data.py .` checks the Figure 6 inputs. With the [temporal reconstruction](../gallery/current/source/temporal/README.md) available locally, run `python3 hub/explorer-source/derive.py gallery/current --check` to verify Figure 5 aggregates. The standard offline build uses the reviewed snapshots. DM Sans and Lora and their licence texts are in [fonts](explorer-source/fonts).

For the full offline interaction suite, install Playwright and Chromium and run `python3 hub/explorer-source/ui_check.py`. For local screenshots run `python3 hub/explorer-source/webtest.py`. Set CHROME_BIN to an existing Chromium executable if needed. Screenshots go to the local proof directory. For an intentional revision, check the source decisions, product digests, figures, card, CSV schema and Croissant record sets first. Run `python3 hub/freeze.py` and review the manifest diff. Do not regenerate a digest merely to silence a mismatch.

## Deployment

The [GitHub Actions workflow](../.github/workflows/publish-hub.yml) validates changes under hub/ or to the workflow on main. A normal freeze sets request_upload to false. A manual dispatch on main requests publication. Maintainers can also run `python3 hub/freeze.py --request-upload` after review and push the manifest on main. Restore validation-only mode for the next draft with `python3 hub/freeze.py`. Its only targets are the personal **private** [dataset](https://huggingface.co/datasets/zlysunshine/web3ai4io-sd) and [static Space](https://huggingface.co/spaces/zlysunshine/web3ai4io-explorer). It uses the replication repository's HF_TOKEN secret only in the Hub upload and authenticated read-back steps. The loader and runtime checks use fixed personal targets. The browser receives a verified copy of the application without a token. No token belongs in code, commit messages, artefacts or browser input on the site. A missing secret prevents upload.

The workflow verifies the source SHA, manifest, account, ownership and visibility. Each destination receives a release record with the GitHub revision and file digests. The Space record points to the dataset commit. A read-back verifies each remote blob. The two Hub commits are independent. If a later step fails, inspect both revisions before retrying. The existing organisation release remains separate.

For a public organisation copy, update the dataset and Space links, file-specific attribution, Croissant URLs and revision pointers. Test downloads and the teaching route without login. Archive the exact public package in a suitable durable repository before citing a DOI. A working teaching site cannot replace the data deposit.

### Testing a published version

For read-only verification, set request_upload to false and request_verification to true in the manifest. A normal freeze clears both requests. The workflow checks private visibility, compares the downloaded payload against the manifest and checks which dataset revision the Space uses. It loads the three main configurations directly by revision and replays every configuration from the exact snapshot. The browser tests use the verified HTML without credentials and compare CSV downloads against the downloaded tables. No private files are uploaded as Action artifacts.
