# Check RxNorm IDs with rx_arrow

The optional [rx_arrow](https://github.com/cnusrini/rx_arrow) example checks that
input identifiers exist in a local RxNorm bundle before `Audit.from_dir(...)`.
It saves concept names, term types, synonyms and the bundle manifest in
`rx-arrow-validation.json`. Input values and IDs are never rewritten.
Membership in a terminology release does not prove that a drug was assigned the
correct ID, nor does it establish clinical or coverage correctness.

Install the optional library from the API revision reviewed for this example:

```sh
python -m pip install "rx-arrow @ git+https://github.com/cnusrini/rx_arrow.git@eefe38322c272551a6571c97007f0baa643f3e79"
```

Prepare a local bundle with that project's documented `rx-arrow build` command
and a permissible RxNorm release. Retain its manifest and source provenance.
The two repositories' invented demos use different IDs; they are not a shared
terminology fixture and cannot be combined as if they represented real drugs.

From this repository, use a complete normalized export with a matching bundle:

```sh
python examples/02_rx_arrow_validation.py export --bundle rx_bundle --out results/rx-checked
```

The [script](https://github.com/cnusrini/formulary-audit-pdf-vs-machine-readable/blob/main/examples/02_rx_arrow_validation.py)
uses the existing loader and relational validation, checks every nonempty source
ID through `RxGraph.load(...).lookup(...)`, and stops before auditing if any ID
is absent. Missing IDs are reported for review, never silently dropped or replaced.
Other bundle errors propagate. Concept details are a sidecar; audit matching still
uses the original IDs. Input hashes must match between checking and auditing.

Use the rx_arrow bundle that fits the source dates and explain your release
selection. An ID absent from an older or filtered bundle may still be valid in
another release. This integration is an optional local preprocessing example,
not a built-in hook or an additional formulary-audit dependency.
