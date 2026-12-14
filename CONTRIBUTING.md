# Contributing

Use a descriptive feature/ branch based on latest remote dev and open a PR into
dev. Do not commit directly to main or dev. Merging requires maintainer approval.

Install `.[dev,docs]` and run the checks in docs/reproducibility.md. Add tests for
behavior changes. Semantic changes require a rules version bump, explained
outcome effects, and independently justified labels. Generate schema changes
using scripts/generate_schemas.py. Keep LICENSE and LICENSE.txt identical.

Do not commit private data, credentials, proprietary notebooks, or issuer source
documents. Distinguish invented examples from verified research evidence. File
bugs through GitHub issues with versions and a minimal shareable example.

Keep maintained manuscript and build-guide copies synchronized with changes to
schemas, rules, CLI behavior, examples, versions and results. Keep those private
working documents and local attachment directories outside Git. Do not publish
independent verification, real study results or DOIs before the evidence exists.
