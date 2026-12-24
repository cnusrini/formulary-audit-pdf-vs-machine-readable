# Reproducibility review response

This tracks the v0.3.0 review against the v0.4.0 development revision. The
review's successful reproduction is retained as evidence for v0.3.0, not replaced
with a claim that real payer research has been completed. The maintained study
cohort remains BSW TX 2026, Harbor TX 2027 and AvMed Standard FL 2027.

| Item | Status | Resolution or remaining evidence |
| --- | --- | --- |
| B1 default branch | Resolved in v0.3.1 | PR #3 merged the implementation and matching LICENSE files into main; v0.3.1 is tagged there. |
| B2 reconstructed PDF flags | Software fix; source work pending | Sample schema 2.0.0 records origin, masks reconstructed/unverified PA/ST/QL to NULL and retains raw values separately. An extracted origin is a producer assertion, not independent verification. |
| B3 study fixture | Pending research | No 120-unit real fixture is claimed. The target remains 20 verified matches and 20 verified mismatches per study payer. The cohort follows the three supplied sample payers and years; current selected rows require independent verification. |
| B4 working notes | Current tree cleaned; history remains | Local workflow notes are untracked/ignored; public contribution guidance is retained. Historical Git trees, tags and source archives still contain earlier versions. See the history note below. |
| H1 denominators | Addressed | Explicit eligible-union and eligible-both-source shares and denominator counts are exposed. matched_pct remains a documented union alias for compatibility. Rules 1.1.1 includes the cohort identity update; expected classifications are unchanged. |
| H2 zero-cost tier | Contract clarified and tested | Source label 0 maps to a positive ordinal in tier_map; rank 0 remains invalid. A test exercises this path. No unverified AvMed tier map is published. |
| H3 provenance | Optional strict gate implemented | validate/load/run/match/fixture check accept --require-provenance. It checks URLs, hashes, versions and PDF/policy pages; existing models require valid capture dates. Published research fixtures will invoke the strict gate in CI. This is structural checking, not human verification. |
| H4 producer identifiers | Current annotations cleaned; history remains | Internal warehouse/system descriptions were replaced with neutral text; numerical values and public URLs were retained. Origin labels were added and checksums regenerated. Original private attachments are not redistributed. |
| H5 aggregates | Research pending | Producer summary claims remain separate and cannot be reproduced from selected rows. They are excluded from the manuscript's result table. Full permissible study exports and source-rights review are still needed. |
| H6 real policy run | Pending research | Applicable policy records and independently checked real outcomes are not yet available. Invented policy tests do not substitute for this evidence. |
| M1 dependencies | Tested constraints added | requirements-lock.txt pins the tested environment; CI uses constraints across supported systems/Python versions. Installation/build instructions explain scope and isolation. |
| M2 release identity | Partly resolved | v0.3.1 has a GitHub release on main. v0.4.0 is a development revision. Zenodo access and an issued DOI remain pending. No DOI is invented. |
| M3 cohort wording | Addressed | BSW TX 2026, Harbor TX 2027 and AvMed Standard FL 2027 define the study cohort, following the supplied datasets. The demo uses corresponding IDs with invented values. |
| M4 repeated commands | Addressed | README specifies new paths or renaming prior outputs; no destructive force flag was added. |
| M5 reproducible CSV | Addressed | CSVs contain data only with LF newlines; hashes/timestamps/runtime metadata live in JSON. Regression tests compare repeated-run CSV bytes. Old snapshots need their matching rule version. |
| M6 circular labels | Addressed | Stored-label agreement is described solely as a parsing check. Nullable comparison results are separate from producer label checks. |
| M7 failed DB retries | Addressed for SQL failures | The error identifies the retained diagnostic database and tells the caller to rename/remove it or choose a new destination. Existing databases are never overwritten. |
| L1 stale versions | Addressed | Non-release-specific data notices use current-version wording; historical benchmark outputs remain versioned evidence. |
| L2 module entry | Implemented | python -m formulary_audit supports the CLI and is tested. |
| L3 boolean help | Clarified | Version options explicitly say no value is required; the tested Typer renderer may still display a generic bool annotation. |
| L4 author metadata | Author confirmation pending | Contact metadata retains the supplied Gmail address. Different Git author email aliases do not change the contact identity; history is not rewritten. Affiliation reconfirmation and ORCID remain author decisions. |
| L5 synthetic rate | Addressed | README and packaged demo state that the constructed 27.3% share is not a payer prevalence estimate. |

## Historical exposure and archive identity

Removing a file or changing annotations in a feature commit does not remove them
from earlier commits. Tags v0.3.0 and v0.3.1 include the former workflow file in
their Git trees, and their automatic source archives can reproduce it. Historical
source distributions include the earlier producer annotations. The wheel package
does not include the root workflow file or payer sample JSON.

No history rewrite, force-push, tag replacement or release deletion has been
performed. A maintainer decision must establish whether to preserve those
published references or replace history and retire affected archives. Rewriting
would change commit identities, invalidate existing links and affect other clones;
it would not recall already downloaded copies. The public revision removes this
material from the current tree while preserving private originals locally.

Private attachment directories remain ignored: removing that ignore rule would
make accidental publication more likely. Local absolute paths are not needed in
public contribution guidance. Historical archives have not been described as clean.

## Verification

Local checks: 200 tests pass with 99.85% statement coverage; lint, formatting,
strict type checks, schema drift, rule baseline and strict documentation build pass.
The invented fixture remains 39/39; default synthetic shares are 27.3% of the
eligible union and 33.3% of eligible shared keys. Neither is real research evidence.
New sample databases must be imported with schema 2.0.0; the old 1.0.0 database is
rejected by the report writer. Results with source versions/hashes still need
independent review before being described as a verified payer study.
