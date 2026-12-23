# Repository submission artifact checklist

Audit date: 23 December 2026. Scope: `feature/reproducibility-hardening`, PR #10.
**The repository has most implementation artifacts, but submission readiness is
not complete.** Hosted documentation, the formal v0.4.0 archive/DOI, independent
payer evidence and author decisions remain open. This checklist does not certify
eligibility for SoftwareX, JOSS or JMLR MLOSS.

## Reproducible execution and evidence

| Item | Status and evidence |
| --- | --- |
| Tiny public synthetic data | Present in `examples/synthetic/` and packaged `src/formulary_audit/demo/`, including explicit data licenses and 39 expected classifications. No raw NLM/FDA download or server is required. `data/fixture/` is reserved for the independently verified research fixture; directory naming is not evidence of completeness. |
| One-command execution | `formulary-audit quickstart --out demo_run` copies inputs, audits, verifies the fixture and writes reports. Dependencies must already be installed. Execution uses local files. |
| Offline tests | Tests use committed fixtures and temporary local files; dependency installation may require network access. The full suite is 200 tests. A five-second full-suite guarantee has not been established. |
| Rerunnable correctness scripts | `benchmarks/run_fixture.py`, `producer_agreement.py` and `payer_stats.py` exist. Invented fixture correctness is not clinical accuracy or an independent payer study. |
| Timing proof | `benchmarks/run_smoke.py` records subprocess wall time, commands, return codes, software versions, platform, commit and working-tree status. Run `python benchmarks/run_smoke.py > smoke.json` after installing `.[dev]`. It does not measure memory, installation time or full-export throughput. Local timings vary. |
| Paper-to-result traceability | Real research results remain pending. Each future speed, memory or accuracy claim needs a committed script, input hashes, environment and result manifest under `benchmarks/results/`. Existing historical outputs must retain their original scope/version. |

The quickstart is small and runs without a service. The suite and coverage run
have different costs. Do not turn an observed local duration into a portable
performance promise. No new paper performance claim is made by this audit.

## Archiving and citation

| Item | Status and evidence |
| --- | --- |
| Version tags/releases | Existing public prereleases v0.3.0 and v0.3.1; v0.4.0 remains an unpublished draft. It must be rebuilt from the approved final commit before publication. |
| Exact source version | Review summary pins the implementation commit. Final paper metadata must identify the actual released version and permanent source reference, rather than moving `main`. |
| Citation metadata | Root `CITATION.cff` and `.zenodo.json` are present. The candidate citation version is 0.4.0; it is not proof of a published archive. |
| Zenodo DOI | Pending. Confirm repository integration or archive manually, verify the public version record, then record its real DOI. Metadata files do not mint one by themselves. |

## Verification and documentation

| Item | Status and evidence |
| --- | --- |
| Multi-platform CI | `.github/workflows/ci.yml` covers Linux/macOS/Windows and Python 3.11–3.13. The README badge reports `main`, not the feature branch. |
| Coverage | Local rerun: 200 tests pass, 99.85% statement coverage. CI enforces a 90% floor and verifies the README's measured badge value. This is code coverage, not scientific accuracy. |
| Latest checked remote revision | At documentation revision `956dbca`, Linux/Windows, quality and distribution checks passed; six duplicate-run macOS jobs were cancelled. That revision cannot be described as a fully passing matrix. Check the current PR head before merging. |
| Documentation sources | `mkdocs.yml`, installation/CLI/API documentation, worked example and reviewer walkthrough exist. Strict MkDocs build passes locally. |
| Hosted documentation | Pages configuration was not returned by the GitHub API (HTTP 404); a live site has not been verified. The added `.github/workflows/docs.yml` builds strictly and deploys only from `main`, using GitHub Actions Pages. Enable Pages with Actions as the source, merge through the approved workflow, then verify the deployed URL and all tutorial/API links. The current repository-docs badge intentionally remains unchanged until hosting works. |

Intended site after deployment:
`https://cnusrini.github.io/formulary-audit-pdf-vs-machine-readable/`.
Do not cite this as live documentation until the deployment succeeds.

## Governance and distribution

| Item | Status and evidence |
| --- | --- |
| License | Root `LICENSE` and `LICENSE.txt` contain identical Apache-2.0 terms. The second filename supports the SoftwareX convention; these are not two different software licenses. Data rights are stated separately. |
| Per-file notices | Python and SQL source files include SPDX identifiers. JMLR MLOSS asks for licensing terms mentioned in each source file; it does not prescribe SPDX as the only syntax. |
| Community/security | `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` and `SECURITY.md` exist. Four contributor issues are open; their existence alone is not evidence of outside adoption. |
| Build/install | `pyproject.toml` defines wheel/source builds. CI builds and installs the wheel in a fresh environment outside the checkout. |
| Clean archives | `scripts/check_distribution.py` now rejects version-control files, macOS metadata, caches, private attachments and local databases in wheel/source archives. CI runs it after building. Source distributions also include community/security and Zenodo metadata. |

## Journal guidance and limits of this checklist

The general request is sound, but the journals do not share one universal list:

- [JOSS review criteria](https://joss.readthedocs.io/en/latest/review_criteria.html)
  require documented functionality, installation, examples, API and open-source
  practice. They specify at least six months of public development for recently
  created public repositories, alongside sustained development and community
  evidence. A repository created in December 2026 does not establish that history.
  A static checklist or newly opened issues cannot substitute for it.
- [JOSS submission guidance](https://joss.readthedocs.io/en/latest/submitting.html)
  places the tagged release and archival DOI after successful review. A DOI is
  important, but its absence before initial review is not a universal desk-reject
  rule. The review criteria do not prescribe MkDocs, GitHub Pages, a five-second
  test suite or a universal numeric coverage threshold.
- [JMLR MLOSS guidance](https://www.jmlr.org/mloss/mloss-info.html) considers
  website accessibility, expects coverage close to 100%, asks for per-source
  licensing notices and clean archives, and requires evidence of an active user
  community. It does not mandate GitHub Pages specifically. Its machine-learning
  scope and this project's contribution to that field would need justification.
- [SoftwareX author guidance](https://www.sciencedirect.com/journal/softwarex/publish/guide-for-authors)
  and its current template remain the authority for the version/code metadata
  table. This page was unavailable during the 23 December recheck; the prior
  22 December review is documented in publication readiness. Confirm the exact
  current template and archival field requirements before submission rather than
  treating every assertion in a cross-journal checklist as verified policy.

The private manuscript and build guide remain separate from public repository
artifacts. Independent BSW TX 2026, Harbor TX 2027 and AvMed Standard FL 2027
three-source evidence, source rights, author declarations and release/DOI decisions
remain necessary. See [publication readiness](publication-readiness.md).
