<!-- SPDX-License-Identifier: MIT -->
# Maintainer Workflow Review — offline supply-chain checks

**Version 0.2.0** · First published 10/21/2026 · Input-handling revision 0.1.1 on 10/24/2026

Review selected GitHub Actions patterns in a local checkout. The tool reads workflow text and points maintainers to specific lines. It never runs those workflows. Inspect the reported context before making a decision.

## Run

Use Python 3.10+ and the standard library. Run the first two commands at the portfolio root. For the third, supply the path to another local checkout you are authorized to review. No network or token is needed.

```sh
python -m unittest discover -s maintainer-security -v
python maintainer-security/workflow_review.py --explain .
python maintainer-security/workflow_review.py /path/to/your/repository
```

The tool reads direct `.yml` and `.yaml` files in `.github/workflows/` in filename order. JSON output contains rule IDs, relative paths, line numbers, counts and status codes. Line `0` denotes a file-wide observation. `--explain` adds one `guidance` entry per distinct rule. Source text stays out of the report. Filenames can still be sensitive.

| Exit | Outcome | Next step |
| --- | --- | --- |
| `0` | `NO_RULE_MATCHES` | Inspect what the rules cannot see, including the contents of pinned Actions. |
| `1` | `REVIEW_REQUIRED` | Check each cited line in the original file and follow the relevant data flow. |
| `2` | `NOT_ASSESSED` | Resolve the input issue. Any results are partial. `workflow_count` counts only completed files. |

## Try a synthetic example

Start Python in `maintainer-security/`. This example examines text in memory and needs no checkout of a third-party action.

```python
from workflow_review import review_text

sample = "on: push\npermissions: {}\nsteps:\n  - uses: example/check@v1\n"
signals = review_text("example.yml", sample)
assert [(item["code"], item["line"]) for item in signals] == [("UNPINNED_ACTION", 4)]
```

The tag can move. Check the upstream project, review the intended revision and confirm the full commit hash before updating a workflow. A match alone supplies no evidence of compromise.

## Rules (review signals, not vulnerability verdicts)

| Rule | Meaning |
| --- | --- |
| `UNPINNED_ACTION` | A `uses:` reference is not pinned to a full 40-digit Git commit SHA. |
| `DYNAMIC_ACTION_REFERENCE` | The action reference is dynamic; manual resolution is needed. |
| `MUTABLE_CONTAINER_REFERENCE` | `docker://` is not pinned to a full SHA-256 digest. |
| `PRIVILEGED_TRIGGER_REVIEW` | `pull_request_target` or `workflow_run` event appears in an event-like position. |
| `UNTRUSTED_EXPRESSION_REVIEW` | Selected issue/comment/PR title or body expressions warrant inspection for unsafe interpolation. |
| `UNTRUSTED_CHECKOUT_REF_REVIEW` | PR-head-derived checkout ref appears. |
| `UNSAFE_PR_CHECKOUT_OPT_IN` | GitHub's explicit unsafe PR checkout option appears. |
| `BROAD_WRITE_ALL` | Explicit `permissions: write-all` appears. |
| `NO_EXPLICIT_PERMISSIONS_FOUND` | No conventional `permissions:` key was found by the textual check. |

The code uses deliberately conservative **textual heuristics**, not a YAML parser or a semantic Actions analyzer. It can miss threats or flag harmless constructs. YAML aliases, inline/multiline structures, event scoping, inherited token permissions, expression flow, remote action trust, image provenance and complex shell quoting require independent inspection. Pinning a SHA limits mutable-tag risk; it does **not** prove the pinned code is trustworthy. Local actions (`./...`) are excluded from remote pin checks but still need code review. `NO_RULE_MATCHES` never means `SAFE`.

The [portfolio CI workflow](../.github/workflows/verify.yml) runs the authored tests on pushes and pull requests targeting `main`. You can inspect [hosted runs by commit](https://github.com/KingStephan18/research-portfolio/actions). No third-party checkout is reviewed automatically.

## Threat model, verification and appropriate tools

Use a stable, operator-controlled local tree. The tool rejects observed symlinks at the supplied root, `.github`, `workflows` and workflow-file levels. It checks Windows junctions when `Path.is_junction` is available (Python 3.12+). Ancestor paths and concurrent replacements require separate controls. Use filesystem isolation for unfamiliar input.

The CLI accepts UTF-8 with or without a byte order mark. It scans up to 100 workflow files, 1,000 directory entries, 256 KiB per file and 1,000 findings in total. The read includes one extra byte to detect growth. Blank or comment-only files return `EMPTY_WORKFLOW`. A finding limit breach produces `TOO_MANY_FINDINGS` and discards the incomplete file's results. The CLI reports input errors without copying exception text. These file and report limits apply to `audit_root`, while `review_text` takes a caller-provided string.

Version 0.2.0 recognizes ordinary quoted keys, block event lists and quoted hash characters. It skips YAML-looking fields in multiline `run` scripts while still checking selected expressions there. A missing directory or an unreadable workflow leaves the assessment incomplete. The tool cannot establish origin, signatures, effective privileges or runtime behavior. Keep release authorization separate.

Prefer GitHub's own security settings and CodeQL, OpenSSF Scorecard, dependency review, secret scanning, manual threat modeling, independent security review and tested incident-response procedures for production use. These tools complement, rather than validate, this prototype.

Research and practical controls: [global threat model](THREAT_MODEL.md), [original Permission Boundary Lab](../permission-boundary/README.md), [references](../SOURCES.md), [test evidence](../VALIDATION.md). No outside sponsor, formal certification, customer adoption or independent evaluation is claimed.

## 10/24/2026 regression audit

Five added tests cover denied directory access, failing metadata reads, a file growing after its size check, workflow-count limits and total directory-entry limits. The recorded Python 3.13.5 Linux run passed **25 tests** at that revision. The original fixture describing read-only permissions was also corrected to valid block-style YAML. See [the public audit](../security-research/AUDIT_2026-10-24.md) and [current verification](../VALIDATION.md).
