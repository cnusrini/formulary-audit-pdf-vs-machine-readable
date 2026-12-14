# Entirely invented demonstration

39 invented units cover every primary outcome, contradictory policies,
noncoverage exclusions, unmapped rows, and policy-only records. Names, numeric
IDs, plan IDs, and evidence URLs are fake. Do not use them as payer or RxNorm facts.

Regenerate with `python scripts/generate_synthetic.py`; expected labels are
specified independently of the engine. Check using:

```sh
formulary-audit fixture check examples/synthetic
```

Data: CC BY 4.0. Attribution: formulary-audit contributors, version 0.1.0,
https://github.com/cnusrini/formulary-audit-pdf-vs-machine-readable.
Legal code: https://creativecommons.org/licenses/by/4.0/legalcode

The constructed default match rate (27.3%) is not a payer prevalence estimate.
Cases were deliberately selected to exercise all outcomes, including errors.
