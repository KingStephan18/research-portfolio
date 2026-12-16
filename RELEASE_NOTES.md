# Release notes

## Unreleased — 12/16/2026

### Changes for maintainers

- **Maintainer Workflow Review 0.2.0** recognizes quoted keys, block event lists and UTF-8 byte order marks. It separates multiline script text from workflow fields and adds optional `--explain` guidance. Empty or comment-only workflows and reports exceeding 1,000 findings now return `NOT_ASSESSED` with exit `2`. Check the [input limits and exit codes](maintainer-security/README.md) when consuming JSON.
- **Permission Boundary Lab** adds [revision-bound approval](permission-boundary/README.md#bind-approval-to-a-revision) for synthetic publish and delete decisions. The original matrix remains scope-only. Supply both `grant_id` and `revision_sha256` on a bound approval and pass the current digest independently. Invalid or incomplete binding fields fail closed. The runner rejects empty matrices and hashes the exact scenario bytes it parses.
- **Evidence Ledger** adds [source tracing](evidence-ledger/README.md#trace-a-claim) with `--explain`. Default output stays byte-identical. The trace distinguishes shared origins, contradictory records and reconstructions.
- **Verification** checks integrity before running suites and after reproducing results. `--manifest-only` skips the suites and samples. `--print-manifest` emits a review draft. CI checks for tracked files matching ignore rules and unexpected tracked changes after the run. [Reproduction steps and results](VALIDATION.md)

### Research and access

- The [research skill](skills/evidence-led-research/SKILL.md) includes a worked source-independence example and a record for checking AI-generated claims. Its procedure grants no permissions.
- The site links to maintained code and the archived downloads separately. It adds a high-contrast focus outline in the evidence viewer and four more claim summaries when JavaScript is unavailable. [Accessibility checks](ACCESSIBILITY.md)
- Added [contribution guidance](CONTRIBUTING.md) and [security reporting instructions](SECURITY.md). The [24-file MIT grant](LICENSING.md), original synthetic inputs, screen materials and 16 embedded downloads are unchanged.

The local run passed 147 tests with no skips, reproduced both JSON reports and checked 51 manifest entries. The permission report changed only in the guard's source digest. The results describe authored fixtures. This entry records a candidate for review.

---

## Scoped MIT licensing of technical components — 11/14/2026

- Added standard MIT terms (`LICENSE`) applying **only** to the exact 24
  technical files listed in `LICENSING.md`.
- Added file-specific SPDX notices for commentable source/configuration/docs;
  JSON fixtures are expressly included by exact path.
- Updated current-facing documentation while preserving historical audit
  records, contribution/AI provenance and project boundaries.
- Creative writing, acting materials, genealogy/identity research examples,
  website/bundles and other research notes were **not** relicensed.
- No GitHub account, branch settings, private stores or external products
  were altered as part of this licensing decision.
- Local Windows verifier `OVERALL: PASS` (106 tests passed, 2 skipped),
  47 manifest entries verified. GitHub CI was pending at this checkpoint.

---

## Local candidate maintenance — 11/14/2026

This section records the prepublication state on 11/14. For later hosted results, see [verification history](VALIDATION.md).

- Reproduced a Windows SHA-256 manifest/line-ending mismatch under system `core.autocrlf=true`; added `.gitattributes` to enforce LF for manifest-covered text files on new checkouts.
- Reproduced and fixed a Windows `cp1252` Unicode-output failure in Evidence Ledger by making CLI stdout and test subprocess encodings consistent.
- On Windows 11/Python 3.13.15, the candidate passed 108 authored tests (106 passed, 2 skipped for symlink privileges). Regenerate the final manifest after all documentation edits and rerun the verifier before publication.
- Added a proposed minimal GitHub Actions workflow with pinned official actions and read-only token permissions; no CI run has yet been claimed.
- Updated the profile README and portfolio's maintainer-facing inspection path, preserving archived edition 4.2 assets, creative work and AI-authorship provenance.
- No license, public commit, merge, GitHub settings, user account, or historical archive was changed.

---

## Live repository maintenance — 10/24/2026

- Added current cybersecurity research to the existing website navigation and page; corrected its stale footer edition label. The 16 embedded edition 4.2 downloads are unchanged.
- Maintainer Workflow Review 0.1.1 now handles metadata/enumeration failures without a traceback, bounds the actual file read and streams directory entries with explicit limits; five regression tests were added.
- The repository verifier now rejects empty, malformed, duplicate, incomplete or unsafe manifests, checks complete non-ignored artifact coverage, and reports subprocess failures cleanly.
- Added 15 repository-audit tests and reran the full suite: 108 tests pass in the documented environment. Updated sources, validation and the public research log.
- No license, repository permissions, private data stores, archived download contents or original teaching datasets were changed. See [audit evidence](security-research/AUDIT_2026-10-24.md).

## Historical edition notes

### Edition 4.2 — image-free portfolio

09/26/2026. Preserves the technical source code, synthetic datasets and existing screen-development prose. Personal images are omitted from every publication surface, including nested downloadable archives and PDF objects.

The release bundle is assembled from the audited source allowlist, without Python bytecode or cache directories. Embedded downloads are synchronized with their source files. The all-samples archive has its own manifest and excludes the website to avoid recursive packaging.

The Quiet Stage, South Bank, After Hours and Casework: Unknown are written development materials, not professional credits or a showreel. Technical samples remain AI-assisted demonstrations, not production security tools or independent evaluations.

Local validation is not proof of deployment. See VALIDATION.md for the checked scope and limitations.

Title maintenance: **Casework: Unknown** is synchronized across the page, profile, Markdown files, PDF and embedded downloads. The concept itself and both technical demonstrations are unchanged.
