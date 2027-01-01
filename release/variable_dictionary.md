# Reading and regenerating the variable dictionary

The [field dictionary](variable_dictionary.csv) contains one entry per component, table path and column at source revision `379fa57b`. All 42 study tables are described (251 core fields and 260 ecosystem fields). File-level decisions in [the rights register](rights_manifest.csv) determine which CSVs may accompany this documentation.

Read **record_unit**, **frequency** and **sample_scope** together before pooling observations. An irregular event is indexed by its timestamp. One UTC day of issuer activity produces a different number of records from one observation per chain, hour or economic release. **csv_schema_type** records the type in the frozen schema. **interpretive_type** identifies dates, flags and numbers whose native representation may be text. Preserve identifiers as strings and carry the currency or unit column when joining data.

**range_kind** distinguishes the observed minimum and maximum, a field's observed date span, the study design, an eligibility constraint and the sampled population. For mixed tables, numerical ranges and examples of `value` and `initial_value` are calculated separately for each series or metric and its recorded unit. A time range can describe the observation or document date without identifying a public availability date. For example, actual publication timestamps are empty in the shared macro-observations file; consult the BLS first-release records for their separately recorded release clock.

**example_status** identifies actual examples in an authorized canonical CSV, public design values and schematic formats. Numerical source data and free text from withheld tables are represented by format examples or publicly documented design categories. An illustrative form conveys a data encoding and carries no observed value. When an allowed column is entirely empty, its example records that fact. The number of empty strings reported for an eligible column does not count uncollected units that never entered that table.

The [table profiles](variable_tables.tsv) and [core field notes](core_variable_notes.tsv) supply documented clocks, units and meanings where the archived source's dictionary is sparse. The generator checks each eligible source file hash, confirms its row count and actual field order against the frozen schema, and emits exactly 511 unique field entries. It calculates empirical ranges only for specified supported observations. Fields in held files need only their study schema; the program does not open their payloads.

From the repository root, provide the `ecosystem` directory created by the table restore workflow. Its child directories include `solana`, `base`, `bsc` and `shared`. Python 3.11 or newer with the standard library is sufficient.

```sh
python3 release/build_variable_dictionary.py --ecosystem work/tables/ecosystem --out work/variable_dictionary.csv --tex work/variable_dictionary.tex
cmp work/variable_dictionary.csv release/variable_dictionary.csv
```

The optional TeX output is the appendix named *Variable dictionary and observation clocks*. The frozen source dictionaries provide the original identifiers, archival units and validation basis. [Core dictionary](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/379fa57b7a29d1a69693ab3b8d17f3943933acb8/pilots/shilin_v2/reproduction/p4_sealed/data_dictionary.csv) · [Ecosystem dictionary](https://github.com/Global-Nomad-Nexus/Web3AI4IO-SD-Template/blob/379fa57b7a29d1a69693ab3b8d17f3943933acb8/ecosystem-context/metadata/fields.csv)
