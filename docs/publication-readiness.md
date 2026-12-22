# Publication readiness

Version 0.4.0 (development) is an initial implementation, not a submission-ready research
release. A directory layout alone does not establish SoftwareX acceptance.

The repository now includes 150 selected producer-supplied PDF/JSON records from
BSW TX 2026, Harbor TX 2027, and AvMed standard FL 2027. They do not include policy
records, source capture dates, or coverage flags, and are not independently
verified. The research cohort remains BSW TX 2026, Harbor TX 2027 and AvMed Standard FL 2027; complete
normalized exports and independently checked policies remain open. The supplied sample payers define that study cohort; their selected rows remain
importer examples until independently verified.

The source URLs embedded in those files were checked on 13 December 2026.
All three PDFs and the full AvMed (3,668 records) and Harbor (4,092 records)
JSON exports were retrieved locally. The BSW JSON hostname did not resolve.
The [retrieval manifest](source-review-2026-12-13.json) records UTC capture times,
sizes and SHA-256 hashes. These snapshots have not been shown to match the
producer's original capture. The sample `stored` values are producer output,
not a separate policy source. Applicable PA/ST policy records and independent
verification remain necessary for a real three-source study. Retrieved issuer
files remain outside Git.

Confirmed author metadata: Srinivas Babu Ratnam, Harvard University,
cnu.srini@gmail.com. ORCID and the remaining declarations are pending.

The initial implementation supplies a package, CLI/API, versioned SQL rules,
validation, reports, evidence snapshots, invented examples, tests, CI, and docs.

Remaining work:

- Obtain applicable real sources, plan years, normalized exports, verified plan
  sets, and tier maps. Approve rules against actual document conventions.
- Create the hand-verified fixture with independent second verification.
- Measure real fixture correctness, producer agreement, and full-export payer
  statistics with traceable manifests. Do not substitute synthetic results.
- Decide whether normalized research exports can be published, with a separate
  source-rights and terms review before releasing real derived data.
- Demonstrate scientific utility and compare related work; no novelty claim is
  established by this implementation.
- Confirm author identities, contributions, contact details, affiliations,
  funding, competing interests, and applicable AI-use disclosures.
- Verify the current official template, word limits, and metadata requirements
  directly before submission; the build guide's limit is not confirmed here.
- Prepare a reviewed release from main, archive the exact version, obtain
  software/dataset DOIs as appropriate, and update citation metadata.
- Enable GitHub secret scanning and push protection separately.

Official references:

- [Author guide](https://www.sciencedirect.com/journal/softwarex/publish/guide-for-authors)
- [Reviewer form](https://legacyfileshare.elsevier.com/promis_misc/softwarex-reviewer-form.pdf)

These files do not create a manuscript, PyPI release, Zenodo deposit, DOI,
GitHub security setting, or journal submission.

## Release and public availability record

GitHub reports repository creation at 2026-12-13 15:23:40 UTC. Published
prereleases already exist: v0.3.0 (2026-12-14 00:17:48 UTC) and v0.3.1
(2026-12-14 02:51:17 UTC). These dates do not prove when a formerly private
repository became public. Do not backdate a release or describe six months of
public availability as already completed. Preserve release timestamps as evidence.

The v0.4.0 release candidate adds the one-command invented quickstart, measured
README coverage, and an optional rx_arrow membership-check example. The intended
formal release must identify the tested commit, wheel, source distribution and
checksums. It remains distinct from a completed real payer study.

The [current SoftwareX guide](https://www.sciencedirect.com/journal/softwarex/publish/guide-for-authors),
checked 22 December 2026, requires public software and the journal template;
no six-month waiting requirement was found on that page. Confirm any separately
communicated editorial requirement directly instead of treating a calendar
anniversary as proof of submission eligibility.

For automatic archiving, enable this repository in the
[Zenodo integration](https://help.zenodo.org/docs/vcs/enable-repository/) before
publishing a release. The presence of .zenodo.json and CITATION.cff does not
prove that integration is enabled or that a DOI was issued. Record an actual DOI
only after a public archival record resolves to the intended version. Enabling
that account integration requires the maintainer's Zenodo access.
