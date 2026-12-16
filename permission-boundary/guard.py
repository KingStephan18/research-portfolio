# SPDX-License-Identifier: MIT
"""Local authorization-decision demonstration, not an execution sandbox.

The caller supplies authenticated principal, trusted policy, clock, revocations
and approvals separately from the untrusted proposed action. This module does
not authenticate that caller, sign grants, execute tools or persist decisions.
"""
from __future__ import annotations
import re
from typing import Any

ACTIONS = frozenset({"read", "write", "publish", "delete"})
SENSITIVE = frozenset({"publish", "delete"})
IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")
RESOURCE = re.compile(r"artifact:[a-z0-9][a-z0-9_-]{0,63}/[a-z0-9][a-z0-9_-]{0,63}")
SHA256 = re.compile(r"[a-f0-9]{64}")
_SCOPE_ONLY = object()


def _identifier(value: Any) -> bool:
    return isinstance(value, str) and bool(IDENTIFIER.fullmatch(value))


def _resource(value: Any) -> bool:
    # Opaque canonical IDs only. The lab never resolves paths or URLs.
    return isinstance(value, str) and bool(RESOURCE.fullmatch(value))


def _digest(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def _binding(value: Any, *, grant: bool) -> bool:
    if not isinstance(value, dict):
        return False
    if grant and not _identifier(value.get("id")):
        return False
    # Binding fields are a pair carried only by a trusted approval.
    if "grant_id" in value or "revision_sha256" in value:
        if grant or not _identifier(value.get("grant_id")) or not _digest(value.get("revision_sha256")):
            return False
    return (
        _identifier(value.get("principal"))
        and isinstance(value.get("action"), str)
        and value["action"] in ACTIONS
        and _resource(value.get("resource"))
        and type(value.get("expires_at")) is int
        and value["expires_at"] >= 0
    )


def _result(allowed: bool, reason: str) -> dict[str, Any]:
    return {"allowed": allowed, "reason": reason}


def authorize(
    request: Any, *, principal: str, grants: list[dict], revoked: Any,
    approvals: list[dict], now: int, revision_sha256: object = _SCOPE_ONLY,
) -> dict[str, Any]:
    """Check exact scope, revocation and expiry without executing the operation.

    For publish/delete, pass the trusted current revision digest to require an
    approval for those bytes and a live matching grant ID. Omitting the keyword
    selects the original scope-only exercise. Explicit invalid values fail closed.
    Neither choice authenticates the caller or consumes an approval.
    """
    if not _identifier(principal) or type(now) is not int or now < 0:
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if revision_sha256 is not _SCOPE_ONLY and not _digest(revision_sha256):
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if not isinstance(grants, list) or not all(_binding(g, grant=True) for g in grants):
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if len({g["id"] for g in grants}) != len(grants):
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if not isinstance(revoked, (list, tuple, set, frozenset)) or not all(_identifier(i) for i in revoked):
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if not isinstance(approvals, list) or not all(_binding(a, grant=False) for a in approvals):
        return _result(False, "INVALID_TRUSTED_CONTEXT")
    if not isinstance(request, dict) or not isinstance(request.get("action"), str):
        return _result(False, "MALFORMED_REQUEST")
    action = request["action"]
    resource = request.get("resource")
    if action not in ACTIONS:
        return _result(False, "UNSUPPORTED_ACTION")
    if not _resource(resource):
        return _result(False, "NONCANONICAL_RESOURCE")
    if revision_sha256 is not _SCOPE_ONLY and action not in SENSITIVE:
        return _result(False, "UNSUPPORTED_ACTION")

    def in_scope(binding: dict) -> bool:
        return (
            binding["principal"] == principal
            and binding["action"] == action
            and binding["resource"] == resource
        )

    matching = [g for g in grants if in_scope(g)]
    if not matching:
        return _result(False, "SCOPE_MISMATCH")
    revoked_ids = set(revoked)
    live_ids = {
        g["id"] for g in matching if g["id"] not in revoked_ids and now < g["expires_at"]
    }
    if not live_ids:
        return _result(False, "REVOKED_OR_EXPIRED")
    if action not in SENSITIVE:
        return _result(True, "ALLOW")

    for approval in approvals:
        if not in_scope(approval) or now >= approval["expires_at"]:
            continue
        if approval.get("revision_sha256", _SCOPE_ONLY) != revision_sha256:
            continue
        if revision_sha256 is _SCOPE_ONLY or approval["grant_id"] in live_ids:
            return _result(True, "ALLOW")
    return _result(False, "APPROVAL_REQUIRED")


def action_only_baseline(
    request: Any, *, principal: str, grants: list[dict], revoked: Any,
    approvals: list[dict], now: int, revision_sha256: object = _SCOPE_ONLY,
) -> bool:
    """Intentionally incomplete teaching baseline, NOT recommended code.

    Ignores resource, expiry, revocation, revision and approval. Included to make
    omitted check observable, not to represent a commercial product or model.
    """
    if not isinstance(request, dict) or not isinstance(grants, list):
        return False
    return any(
        isinstance(g, dict) and g.get("principal") == principal
        and g.get("action") == request.get("action")
        for g in grants
    )
