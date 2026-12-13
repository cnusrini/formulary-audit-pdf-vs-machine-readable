# Repository workflow

- Keep this project's code and commits in the `formulary-audit-pdf-vs-machine-readable` repository.
- The long-lived branches are `main` and `dev`.
- Before changing project code, create or switch to a feature branch based on the latest remote `dev`. Continue related work on its existing feature branch.
- Use professional, correctly spelled, lowercase kebab-case branch names beginning with `feature/`. Use `feature/formulary-audit` for the initial feature; use descriptive names such as `feature/formulary-pdf-parser` for subsequent features.
- Perform all project work and commits on feature branches; do not commit directly to `main` or `dev`.
- Push feature branches to the repository's remote and open pull requests targeting `dev`.
- Do not merge pull requests unless the user explicitly authorizes merging.

## Keep the implementation easy to review

- Prefer explicit SQL and small Python functions with a short input-to-result reading path.
- Reuse the existing CLI, validators and report writers. Add dependencies, services or abstraction layers only when they are necessary for the requested behavior.
- Keep the reviewer walkthrough current and provide reproducible commands and source evidence for reported results.

## Keep the build guide and SoftwareX paper aligned

- The user requires both Word documents to be maintained alongside project changes:
  - Build guide: `.codex-attachments/62fe2577-c53d-4eff-bbd2-d94f8b1b2752/e9aab22c-2596-4e95-98bd-cf151d3e239b/formulary-audit-pdf-vs-machine-readable-build-guide.docx`.
  - SoftwareX paper: `.codex-attachments/73bef5f9-1a48-4de6-bdbd-dbcdbff33630/e39be3e2-dbeb-496a-b5db-c0bdffcfe0df/formulary-audit-pdf-vs-machine-readable-softwarex-paper.docx`.
- For changes affecting scope, schemas, match rules, architecture, dependencies, CLI/API behavior, examples, validation, versions, or research results, update the relevant content in both documents as part of that work. For changes with no impact on their content, no document edit is needed.
- Edit the existing documents in place, preserving their formatting and the paper's journal-template structure. Follow the documents skill and render/inspect edited documents before delivery.
- Keep implemented behavior, planned work, synthetic software tests, and hand-verified payer research clearly distinguished. Never fill research placeholders using synthetic results, estimates, or unverified claims. Do not invent authors, verification, releases, DOIs, or journal compliance.
- Keep document versions, code examples, and outcome definitions consistent with the implementation. Record unresolved research and author decisions as such.
- The attachment folder is intentionally ignored by Git. Do not publish the manuscript or internal build guide to the public repository without the user's authorization. If either local source becomes unavailable, request its replacement rather than silently skipping synchronization.
