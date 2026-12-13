# Formulary audit documentation

Formulary audit checks consistency among normalized source records at
`(payer_id, formulary_id, rxnorm_id)` granularity. It does not extract documents
or establish clinical correctness. Start with the repository README to install
and run the invented example.

- [Reviewer walkthrough](reviewer-guide.md): loaded data to readable results and source code.
- [Schema](schema.md): five tables and relational checks.
- [Rules](match-rules.md): comparisons and denominators.
- [CLI and API](cli.md): commands and database access.
- [Fixture](fixture.md): synthetic and future hand-verified data.
- [Producers](producers.md): preparing exports.
- [Reproducibility](reproducibility.md): verification commands.
- [Publication readiness](publication-readiness.md): remaining research work.
