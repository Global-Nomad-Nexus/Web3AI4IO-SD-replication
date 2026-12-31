# Interpreting and releasing the tables

The [table manifest](table_manifest.csv) fixes the name, row count, canonical CSV SHA-256 and origin of each of the 42 files. The creation-events file is an alias of the registry. The same token must be counted once across these two representations. The [core field dictionary](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/379fa57b7a29d1a69693ab3b8d17f3943933acb8/pilots/shilin_v2/reproduction/p4_sealed/data_dictionary.csv) and [ecosystem field dictionary](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/379fa57b7a29d1a69693ab3b8d17f3943933acb8/ecosystem-context/metadata/fields.csv) document the names, units and meanings under this version.

The [combined variable dictionary](variable_dictionary.csv) covers all 511 table fields. The [reading guide](variable_dictionary.md) explains how to compare observation frequencies, interpret units and reproduce the field examples.

## Aligning observations

| Research object | Key and clock | Interpretation |
| --- | --- | --- |
| Successful creation | Chain-qualified token identity, issuance timestamp in UTC | A platform entry attempt that resulted in token creation. The denominator includes launches without an observed later trade. One address need not represent one person. |
| Platform rule or public announcement | Source record, applicable chain or platform, publication and effective times where documented | Select the version public at the launch time. A date-only record leaves the order of events within that day unresolved. |
| Economic series | Series, unit, reference period, public release time and vintage when available | A September measurement published in October enters the information set in October. A revised observation needs its own vintage. |
| Historical token metadata | Token, scheduled checkpoint, actual completion time, request and parse status | An unavailable response differs from a successfully parsed response with an empty field. A historical image URI supplies a reference, not a redistributable image. |
| Pool and trade follow-up | Proposed key is chain, token, venue, transaction and event ordinal | Native proof of a swap, route coverage and the observation horizon are prerequisites for first-trade and day-30 indicators. Unresolved coverage remains unknown. |

The gallery calendar displays each record on its own clock. An event may be public to all readers while operationally affecting a single chain. The recorded chain or platform is the exposure scope. A common macroeconomic release supplies a shared time reference and does not establish equal exposure or a causal effect.

## File-level review and reproducible dry run

The [rights register](rights_manifest.csv) records a decision for each of the 42 canonical table hashes. Seven source tables can be redistributed under their documented terms. Twelve canonical tables may be distributed as the team's derived records. Six need a narrower derivative and separate review, and seventeen currently have a code-and-documentation route. The [rights review](rights_review.md) provides the evidence and the notices that must travel with the candidate package.

The [dataset card](metadata/README.md), [Croissant descriptor](metadata/croissant.json) and [responsible-use metadata](metadata/rai_metadata.json) describe the candidate distribution. The complete source inventory and field dictionary remain available for all 42 tables. Relative file references in the descriptor and card resolve inside the staged package. The GitHub metadata edition and a hosted dataset distribution have separate publication histories.

The following commands use Python 3.12 and run without Hugging Face credentials. They retrieve only eligible pinned CSVs anonymously, stage their source-specific attribution, and validate the package with the official Croissant reader. For locally restored inputs, add `--tables /path/to/restored` to the last command. The output directory must be new.

```sh
python3 -m venv .venv-governance
.venv-governance/bin/python -m pip install -r release/requirements-governance.txt
.venv-governance/bin/python release/dry_run.py --out build/dataset-candidate
```

The [GitHub Actions dry run](../.github/workflows/data-governance.yml) records checks and the package manifest digest in its job summary. The runner removes its temporary files after the job. A separate publishing decision would be needed to upload a version, validate access as a reader, or assign a permanent dataset identifier. The software licence does not replace the redistribution terms of component data.
