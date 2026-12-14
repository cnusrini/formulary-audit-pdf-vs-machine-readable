# Quick start

Install from a checkout with `python -m pip install .`, then:

```sh
formulary-audit demo --out synthetic-export
formulary-audit validate synthetic-export
formulary-audit run synthetic-export --out synthetic-results
formulary-audit explain synthetic-results --payer avmed_std_fl --rxnorm 1004
```

Read stats.md for counts and audit.json for the snapshot and evidence. All demo
records are invented. Use a new output directory when repeating completed runs.
