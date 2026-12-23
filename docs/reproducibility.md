# Reproducibility

Version 0.4.0 (development) has no independently verified payer results. These commands reproduce software checks
and the entirely invented demonstration:

The supplied BSW, Harbor, and AvMed samples can separately be loaded with
`formulary-audit import-payer-samples data/payer_samples --db analysis/payer_samples.duckdb`.
This rebuilds the local analysis database from committed original JSON, preserving
supplied population summaries separately from calculated sample-label checks.
Checksums are under `data/payer_samples/SHA256SUMS`; no policy or coverage data is
inferred. These are not the independent hand-verified fixture or full export.

Once loaded, run `formulary-audit sample-report analysis/payer_samples.duckdb
--out results/payer-review`. This read-only report contains selected-record
statistics, drug evidence, separate supplied aggregate claims, and input hashes.
See `reviewer-guide.md` for the concise source-code walkthrough.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev,docs]'
ruff check .
ruff format --check .
mypy
pytest --cov --cov-report=term-missing
python scripts/generate_schemas.py --check
mkdocs build --strict
formulary-audit fixture check examples/synthetic
formulary-audit run examples/synthetic --out results/demo
python -m build
```

On Windows activate with `.venv\Scripts\Activate.ps1`. CI targets Linux, macOS,
and Windows on Python 3.11–3.13. A separate installed-wheel smoke test runs
outside the checkout. Installation needs dependencies; audits run locally.

Generators are deterministic. Synthetic expected labels do not call the engine:

```sh
python scripts/generate_synthetic.py
python scripts/generate_schemas.py
git diff --exit-code -- examples/synthetic data/schema src/formulary_audit/schema/json
```

For research, preserve software commit/tag, rules/schema versions, dependency
environment, input hashes, command/options, and output artifacts. Metadata records
hashes, versions, options, and UTC runtime. Row order and input format must not
change results, though byte hashes change; timestamps naturally vary.

Commit verified publication outputs in `benchmarks/results/` with a manifest
mapping manuscript numbers to commands. If full exports stay private, disclose
that readers cannot reproduce their prevalence estimates. A public synthetic
demo and small fixture do not remove that limitation.

## Tested environment and reproducible bytes

For the tested dependency set, install with
`python -m pip install -c requirements-lock.txt -e ".[dev,docs]"`.
The constraints record the tested Python 3.12 environment (including DuckDB
1.5.6); CI verifies installation on Python 3.11–3.13 and Linux/macOS/Windows.
For isolated builds use the same constraints through an absolute
`PIP_CONSTRAINT` path. Supported dependency ranges remain in pyproject.toml.

Use new output/database paths on every run, or rename previous ones. Never
overwrite a completed snapshot during reproduction. CSV data bytes are stable
across repeated identical inputs; audit.json and companion JSON files retain
changing run metadata. Compare CSVs for results and JSON for provenance.

The real research fixture is still pending. When it is published, CI runs
`formulary-audit fixture check data/fixture --require-provenance`; this is not
a claim that the current invented demo has independently verified evidence.

The README statement coverage badge is checked on Ubuntu/Python 3.12 against
`pytest --cov --cov-report=json` by `python scripts/check_coverage_badge.py`.
It reports software statement coverage, not payer accuracy. The Docs badge links
to maintained repository documentation; it does not claim hosted Pages deployment.
The distribution job exercises `quickstart` from the installed wheel outside the
checkout. Its 39 expected invented unit classifications remain unchanged.

## Repository artifact audit

See the [submission artifact checklist](repository-checklist.md) for the current
release, DOI and hosted-documentation gaps. `python benchmarks/run_smoke.py`
records local quickstart and full-suite timings after installation; it promises
no cross-platform time limit. CI checks built distributions with
`scripts/check_distribution.py`. The Pages workflow deploys from `main` after
merging and enabling the GitHub Actions Pages source; hosting remains unverified.
