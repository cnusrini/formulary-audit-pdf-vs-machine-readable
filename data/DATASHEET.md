# Dataset status

Three real, producer-supplied two-source sample exports are now preserved under
`data/payer_samples/`: BSW TX 2026, Harbor TX 2027, and AvMed standard FL 2027.
Each has 30 matching and 20 nonmatching selected records (150 total), plus
producer aggregates and processing notes. They are not independently hand-verified
or policy-backed and do not replace the planned research fixture. Their supplied
aggregate percentages use the PDF/JSON intersection and are not engine results.
See that directory's README for source reconstruction and licensing limitations.

No real, hand-verified research dataset ships in version 0.1.0.

The 39 example units (13 per payer label), additional unmapped rows, and
policy-only records in `examples/synthetic/` are invented. Numeric RxNorm-like
IDs, fake plans, names, and example.invalid evidence are not real payer facts
or actual RxNorm assignments. Contributors specified labels independently in
`scripts/generate_synthetic.py` without importing the engine. No random selection
is used for these examples.

The planned research fixture has 120 independently verified units. Before adding
it, record sources, versions, capture dates/hashes, plan and tier rationale,
policy applicability, null-code conventions, selection seed/pools, quotas and
shortfalls, verifier identities and independence, dispute resolution, publication
rights, and limitations. See `docs/fixture.md`.

Invented examples cannot estimate payer mismatch rates, validate a producer, or
establish clinical correctness. Full research exports remain private until a
separate publication decision.
