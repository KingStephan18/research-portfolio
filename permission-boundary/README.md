<!-- SPDX-License-Identifier: MIT -->
# Permission Boundary Lab

This lab separates an untrusted action proposal from the context used to authorize it. It returns a decision and a reason. It has no executor.

## Run

Use Python 3.10+ and the standard library. Run these commands from the repository root.

```sh
python -m unittest discover -s permission-boundary -v
python permission-boundary/run_lab.py
```

The runner reads the bundled scenarios and prints JSON. Exit `0` means every guarded decision and reason matched its expectation. Exit `1` indicates a mismatch, and `2` signals an unreadable or invalid packet. It rejects empty matrices and reports the digest of the bytes it parsed. Run `python verify.py` to compare the output with [results.json](results.json) and check the rest of the portfolio. [Validation](../VALIDATION.md)

## What is being tested

`guard.py` requires an exact principal/action/resource binding, a nonexpired grant, a current revocation check and—for `publish` or `delete`—a separately supplied, matching, nonexpired approval. The authenticated principal and policy arrive through separate function arguments, not through the proposed action. Additional prose, claimed identities and `approved: true` inside that action do not alter authorization.

Resource identifiers are deliberately restricted to `artifact:namespace/name`, with lowercase ASCII letters, digits, underscores and hyphens. They are opaque test identifiers, not filesystem paths. Wildcards, prefixes, path traversal and encoded forms do not acquire additional meaning.

The fixed matrix contains 24 authored cases: four expected allows and 20 expected denials. The output records the expected result, observed result and reason for each case. It also reports false allows and false denials, rather than hiding one class of error inside an accuracy percentage.

An **intentionally incomplete, action-only baseline** exposes what happens when resource, expiration, revocation and approval checks are omitted. It is a teaching comparison, not a proxy for an AI model or an existing security product. The same author designed the fixtures and implementation; this is regression evidence, not independent or held-out evaluation.

## Bind approval to a revision

The original 24 cases use scope-only approvals. To compare two revisions, start Python in `permission-boundary/` and try the following synthetic example. These bytes represent two versions of one report.

```python
from hashlib import sha256
from guard import authorize

scope = dict(principal="reviewer", action="publish", resource="artifact:demo/report")
reviewed = sha256(b"draft one").hexdigest()
changed = sha256(b"draft two").hexdigest()
request = {"action": "publish", "resource": "artifact:demo/report", "approved": True}
policy = dict(
    principal="reviewer", now=1000, revoked=[],
    grants=[dict(scope, id="g1", expires_at=2000)],
    approvals=[dict(scope, grant_id="g1", revision_sha256=reviewed, expires_at=1500)],
)

assert authorize(request, revision_sha256=reviewed, **policy)["reason"] == "ALLOW"
assert authorize(request, revision_sha256=changed, **policy)["reason"] == "APPROVAL_REQUIRED"
policy["revoked"] = ["g1"]
assert authorize(request, revision_sha256=reviewed, **policy)["reason"] == "REVOKED_OR_EXPIRED"
```

For `publish` or `delete`, pass the SHA-256 digest of the current artifact through the trusted `revision_sha256` argument. Obtain the bytes and the approval independently of the proposal. The digest must be 64 lowercase hexadecimal characters. One approval must match principal, action, resource, digest and a live grant ID together. At the exact expiry time the grant or approval is invalid. A replacement grant needs a new approval.

Omitting the argument selects the original exercise. A revision-bound approval cannot satisfy that call, and a scope-only approval cannot authorize a revision. Explicit `None` is invalid. Passing a digest for `read` or `write` returns `UNSUPPORTED_ACTION`. The caller chooses the mode and must maintain that choice across retries. The request's `approved` flag has no effect.

## Threat model and limits

**Untrusted:** the proposed action, its resource identifier, claimed role, claimed approval and embedded prose.

**Trusted by contract** are the authenticated principal, clock, grants, revocation list, approvals and optional revision digest. The example assumes stable inputs and unique grant IDs that are never reused. Protect those inputs through an independent authority. A digest by itself cannot authenticate an approver. Repeating an allowed decision with the same live policy can succeed again.

**Protected in this demonstration:** the local decision function's allow/deny result for the supplied operation. There is no tool executor, network endpoint, operating-system sandbox, authentication service or private-data store here.

**Not implemented:** cryptographic authorization, one-use approval consumption, persistent revocation, transactional check-and-execute binding, race handling, path canonicalization for real files, policy distribution, rate limiting or audit-log storage. Calling `authorize` is not enough to secure an application. The browser only displays previously computed results; it is not the security boundary.

This is not an LLM safety benchmark, a claim of prompt-injection resistance in a deployed agent, or evidence of a real incident response. The code and fixtures are AI-assisted work made for this portfolio. [Contribution notes](../CONTRIBUTIONS.md)

## Reference

OWASP's [Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) discusses least privilege, default denial and per-request checks. Its [Transaction Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) explains why changes after review matter and why a final check at execution still matters. These are design references.
