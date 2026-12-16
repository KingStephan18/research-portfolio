# Verification and reproducibility

## Local results — 12/16/2026

The [public checkpoint](https://github.com/KingStephan18/research-portfolio/commit/436314bc1504119dbc56cf0f7d9bd62332563d48) and revised source ran in a restricted Linux environment on Python 3.12.3. The source was read-only. Tests used temporary synthetic files, with no external network, credentials or model calls. All listed tests passed in the full runs with zero skips.

| Check | Public checkpoint | Revised source |
| --- | ---: | ---: |
| Evidence Ledger | 45 | 49 |
| Permission Boundary Lab | 23 | 36 |
| Maintainer Workflow Review | 25 | 35 |
| Repository checks | 15 | 27 |
| **Total tests** | **108** | **147** |
| Matching result files | 2 of 2 | 2 of 2 |
| SHA-256 entries | 49 | 51 |

Two concurrent development runs reached existing CLI test timeouts. Sequential reruns passed with those timeouts unchanged. The full verifier runs the suites sequentially.

The same 24 authored permission cases produced four allows and 20 denials. The guard matched every expected decision and reason. The deliberately incomplete baseline allowed 12 operations that the matrix marked for denial. The new revision-binding tests are separate from that matrix. Only `guard_sha256` changed in the lab result. The default ledger output remains byte-identical.

The hosted [verify run](https://github.com/KingStephan18/research-portfolio/actions/runs/48105241710) and [Pages build](https://github.com/KingStephan18/research-portfolio/actions/runs/48105238748) passed for the public checkpoint. This revision has local evidence only. Check [Actions](https://github.com/KingStephan18/research-portfolio/actions) for the exact commit you use. The revised workflow keeps the `verify` job on Ubuntu 24.04 with Python 3.13, read-only contents permission and full action commit pins.

## Run from the repository root

Review the source and verify its origin before executing it. Use a disposable environment without network access, credentials or sensitive files for unfamiliar code. All three tools and the verifier use the Python standard library. The source targets Python 3.10+ syntax. The table above refers to one Linux interpreter. The earlier Windows record below covers an older revision.

```sh
python -I -B verify.py --manifest-only
python -I -B verify.py
```

The first command runs the verifier itself and launches no test or sample subprocesses. The second checks the inventory before starting any suite, runs the four suites, compares generated JSON bytes with the two committed files and checks integrity again. Require exit status `0` and inspect the test totals and any skips. The full run ends with `OVERALL: PASS` on success. Interpreter flags alone do not provide isolation.

For a focused test, use `python -m unittest discover -s permission-boundary -v`. Substitute `maintainer-security`, `evidence-ledger` or `audit-tests` as needed. [Contribution guide](CONTRIBUTING.md)

## Updating the manifest

An in-tree hash list can detect differences from the recorded bytes. A change to both a file and its hash can still pass. Compare the source and the expected revision through a separate trusted channel.

1. Begin in a clean checkout. Review `git status --short`, the staged and unstaged diffs, and the contents of every new file. Check `git ls-files --cached --ignored --exclude-per-directory=.gitignore` for tracked files hidden by project ignore rules. Keep output files, environments, credentials and private material outside the checkout.
2. From the repository root, write a draft to an unused path **outside** the checkout. The command below uses a POSIX shell or PowerShell 7.4+ with native byte redirection. The output is sorted UTF-8 with LF endings. Use a different filename if one already exists.

   ```sh
   python -I -B verify.py --print-manifest > ../SHA256SUMS.review
   git diff --no-index -- SHA256SUMS.txt ../SHA256SUMS.review
   ```

3. Check that the generator exited successfully. A `git diff --no-index` exit of `1` indicates differences. Review every added, removed and changed path against the intended change. The draft includes eligible untracked files. It excludes the root manifest, Git metadata, bytecode, local environments and listed OS metadata. Do not pipe output into the existing manifest.
4. After review, replace `SHA256SUMS.txt` with the exact draft bytes, inspect the final diff and run both verification commands again. Keep the approved source change and its manifest together. An unexpected mismatch calls for investigation before regeneration.

## Scope and gaps

These are author-directed regression tests. The website checks cover the [documented browser tasks](ACCESSIBILITY.md). All 16 archived downloads matched the earlier page byte for byte. Both ZIPs passed CRC and member-path checks and all 40 listed internal hashes matched. The checks do not establish end-to-end agent behavior, independent security certification or live deployment of this revision.

## Earlier cross-platform verification — 11/14/2026

The public baseline `f533b993` was cloned on Windows 11 with Git 2.55.0 and Python 3.13.15. Under the system `core.autocrlf=true`, the repository's LF-based SHA-256 manifest reported many text-file hash mismatches, while one Unicode CLI test failed on the Windows `cp1252` output code page. A fresh checkout with `core.autocrlf=false` isolated the remaining Unicode failure. Both causes were reproduced before the fix.

The 11/14 candidate added `.gitattributes` for LF checkouts, `PYTHONUTF8=1` for verifier subprocesses and UTF-8 CLI output for the ledger. On the LF-preserving local Windows clone, `python verify.py` reported **OVERALL: PASS** with **106 passed and 2 skipped** because symlink creation was unavailable. Both sample JSON outputs matched committed bytes. The intermediate inventory had 43 entries before the documentation update. The public workflow had yet to run at that checkpoint. [11/14 cross-platform audit](security-research/AUDIT_2026-11-14.md)

---

## Earlier repository validation — 10/24/2026

[Detailed public audit and fixes](security-research/AUDIT_2026-10-24.md).

The 10/24 `python verify.py` run on Python 3.13.5 / Linux passed **108 tests** across the four suites. Both committed JSON results were reproduced exactly. The verifier checked manifest syntax, uniqueness, canonical relative paths, complete non-ignored artifact coverage and content hashes. Empty and incomplete manifests failed. Git internals, bytecode, `.venv`, `.env`/`.env.*` and listed OS metadata were excluded.

Tests added in this audit first reproduced the relevant failure modes and then passed after repair. All 16 embedded downloads and three inline scripts in `index.html` were compared with the previous public version and remain unchanged. The two embedded ZIPs retain valid CRCs, safe member paths and matching internal manifests.

Chromium rendered the staged HTML at 1440×1000, 768×1024 and 390×844, with no horizontal overflow or JavaScript errors; the existing filters and JavaScript-disabled content were checked. These checks used the document contents in an isolated browser: file/localhost URL navigation was blocked by that environment, so this is **not** an anonymous live-site or network-navigation test. CSP script hashes and internal fragments passed separate static checks.

The tests run only local synthetic fixtures; they are not scans of the owner's computer or third-party infrastructure. No Windows execution, other Python-version execution, independent security certification or complete secret-detection claim is made. Source-only analysis and recorded upstream advisories do not validate original vulnerability candidates.

---

## Historical validation record (retained)

### Edition 4.2 · 09/26/2026

## Reproducible technical checks

Run `PYTHONDONTWRITEBYTECODE=1 python verify.py` from the repository root. The environment variable prevents test-run cache files from entering release bundles; it is not a security control. On Windows, use the equivalent environment-variable syntax for your shell.

The source targets Python 3.10+ syntax. Python 3.13.5 was exercised in the build environment. The suite consists of 45 Evidence Ledger tests and 23 Permission Boundary Lab tests. The verifier also regenerates both result files and checks the committed SHA-256 manifest.

## Publication checks

The release audit traverses the source bundle and every base64 download embedded in the HTML, including nested ZIP archives. It checks archive paths, duplicate entries, cache files, image assets, PDF image objects and selected private-data patterns. Individual downloads are compared with their source bytes, and each archive manifest is verified against its own contents.

The page is checked in Chromium at desktop, tablet and phone widths, with and without JavaScript. These local checks do not establish the status of a hosted site; the actual emitted site and repository must be inspected after staging and any authorized publication.

The public page uses typography rather than photographs. No portrait, headshot or recorded acting reel is supplied.

## Limits

Tests are authored regression checks, not held-out evaluation or independent certification. Selected privacy scans are not exhaustive secret detection. Browser checks are not an accessibility certification. The unproduced screen work is not a film credit, audition or professional casting assessment.

## Additive maintainer-security check — 10/21/2026

A separate author-created `maintainer-security` module was added without replacing the original edition 4.2 fixtures. Its **20 deterministic synthetic tests** completed on Python 3.13.5 in the working environment, including review signals for mutable Actions/container references, privileged triggers, PR-derived fields, overly broad tokens, and bounds/error behavior. `python -m unittest discover -s maintainer-security -v` is the reproduction command. The repository's `verify.py` now includes this third suite. The earlier 45 Evidence Ledger and 23 Permission Boundary Lab tests were verified for edition 4.2 but were **not independently re-executed in this extension's temporary working directory**. Do not infer an independent security audit, actual CI execution or validation on other Python versions.

`workflow_review.py` uses deliberately limited text heuristics, not complete YAML parsing or GitHub runtime semantics. A `NO_RULE_MATCHES` result does not mean a workflow is safe; `NOT_ASSESSED` is returned for absent/unreadable workflow inputs. This addition is **not incorporated into embedded HTML downloads**, which remain edition 4.2; published source files and the updated integrity listing are authoritative for the extension. No license was assigned and no GitHub Release was created in this operation.
