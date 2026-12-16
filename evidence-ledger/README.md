<!-- SPDX-License-Identifier: MIT -->
# Evidence Ledger

A small deterministic Python example for reviewing **reference structure**, not deciding truth.

## Scope

The input contains a source registry and claims with manually assigned evidence relations. Sources can be primary, secondary or reconstruction. The author also supplies origin groups. Repeated supporting references in one origin group are counted once.

Output review states:

- `TRACEABLE`: documentary support is declared, no contradiction is declared, and there are no structural flags. This is still not a truth verdict.
- `CONFLICT`: documentary support and contradiction are both declared. Human review is required.
- `REVIEW_REQUIRED`: contradiction without documentary support, or any shared-origin/reconstruction flag without a documentary conflict. Supporting-origin counts remain visible; warning states are not presented as clean passes.
- `UNSOURCED`: no documentary support, contradiction or reconstruction is linked. Context-only references do not establish support.

`SHARED_ORIGIN` flags repeated supporting origins. `RECONSTRUCTION` flags an illustrative source; it contributes neither documentary support nor documentary contradiction. A source cannot occur twice within one claim; split ambiguous statements rather than encoding opposing relations against the same source.

## Use

Use Python 3.10+ and the standard library. Run at the repository root.

```sh
python -m unittest discover -s evidence-ledger -v
python evidence-ledger/ledger.py evidence-ledger/claims.json
python evidence-ledger/ledger.py --explain evidence-ledger/claims.json
```

Both ledger commands emit JSON to standard output. The default report matches [results.json](results.json). Add `--explain` to see the records behind each count, or use `review_dataset(data, explain=True)` in Python. Save any local reports outside the checkout.

## Trace a claim

1. Find `C01` in `claims`. Its `evidence_trace.supports` names `S01` and `S02`.
2. Look up both IDs in `source_index`. A primary log and its secondary summary share the `job-log-01` origin. Two references supply one supporting origin.
3. Keep the claim that the log records completion. Seek an independent receipt before claiming two confirmations. The tool leaves `truth_verdict` null.
4. Compare `C02`, which has both support and contradiction, with `C03`, whose reconstruction supplies no documentary support.

The trace separates `supports`, `contradicts`, `context` and `reconstructions`. It groups reconstructions separately regardless of the supplied relation. The index contains source IDs, kinds and declared origins. Reports include claim text, so treat them as carefully as the input.

Malformed input produces exit status 2 without printing the supplied data. This demonstration accepts only inputs explicitly marked `synthetic: true`, with a 2 MB CLI input limit. Duplicate JSON object keys, non-finite numbers, numeric overflow and invalid Unicode scalars are rejected. The size limit bounds the actual file read. It makes no network request and performs no model inference. Inputs are local files; this CLI is not an upload service or an operating-system sandbox.

## Contents and limits

`claims.json` contains **7 sources and 5 claims**, all invented for this portfolio. See [validation](../VALIDATION.md) for tested environments and current totals. Exit `0` means the checker completed. A dataset containing conflicts can still produce that exit code.

Important failure modes remain outside this checker: a fabricated but well-formed citation; an inaccurate source excerpt; false `supports` labels; wrong origin-group assignments; omitted contradictory evidence; ambiguity inside a compound claim; and a malicious actor deliberately labeling real private data synthetic. Schema acceptance does not validate those things. The synthetic flag is a declared boundary, not an enforced privacy classifier.

C01 deliberately contains a compound statement about completion and independent confirmation. The program flags shared origin, but a person must split and correct the wording. Do not report this result as automated semantic verification.

This is a reference implementation and teaching sample, not a production security product or a benchmark of an AI model. Authorship is documented in [CONTRIBUTIONS.md](../CONTRIBUTIONS.md).

## Historical revision note — 09/26/2026

The original 28-test suite passed before the audit. The first fourteen regression tests exposed eight failures across warning presentation and parser/error handling. Three additional tests exposed Unicode gaps in ignored metadata, nested arrays and object keys. All 45 passed after the revision on Python 3.13.5. The reconstruction-with-support expectation changed deliberately to `REVIEW_REQUIRED`. Reconstruction still does not count as documentary contradiction.
