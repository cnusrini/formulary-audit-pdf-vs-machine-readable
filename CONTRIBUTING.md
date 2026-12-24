# Contributing

Use a descriptive feature/ branch based on latest remote dev and open a PR into
dev. Do not commit directly to main or dev. Merging requires maintainer approval.

Install `.[dev,docs]` and run the checks in docs/reproducibility.md. Add tests for
behavior changes. Semantic changes require a rules version bump, explained
outcome effects, and independently justified labels. Generate schema changes
using scripts/generate_schemas.py. Keep the root code license in LICENSE.txt.

Do not commit private data, credentials, proprietary notebooks, or issuer source
documents. Distinguish invented examples from verified research evidence. File
bugs through GitHub issues with versions and a minimal shareable example.

Keep maintained manuscript and build-guide copies synchronized with changes to
schemas, rules, CLI behavior, examples, versions and results. Keep those private
working documents and local attachment directories outside Git. Do not publish
independent verification, real study results or DOIs before the evidence exists.

## First contributions

See the [good first issue tickets](https://github.com/cnusrini/formulary-audit-pdf-vs-machine-readable/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22).
Each has a bounded scope, starting files and acceptance criteria. The numeric
quantity-limit proposal and HTML prototype are future work, not implemented
features. Maintainer work uses the single retained feature branch; external
contributors should use a fork and discuss their proposed change in its issue.
