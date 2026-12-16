#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline, read-only heuristics for selected GitHub Actions maintainer risks.

Not a YAML parser, vulnerability scanner, CI policy engine, or security verdict.
Never prints workflow content; inputs remain local and are not executed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

MAX_FILES = 100
MAX_DIRECTORY_ENTRIES = 1_000
MAX_FILE_BYTES = 262_144
MAX_FINDINGS = 1_000
SHA40 = re.compile(r"[a-fA-F0-9]{40}\Z")
DOCKER_DIGEST = re.compile(r"docker://[^\s@]+@sha256:[a-fA-F0-9]{64}\Z")
KEY_VALUE = re.compile(
    r"""^[ \t]*(?:-[ \t]+)?(?P<quote>["']?)(?P<key>[\w-]+)(?P=quote)[ \t]*:(?P<value>.*)$""",
    re.ASCII,
)
BLOCK_STYLE = re.compile(r"[|>](?:[+-]?[1-9]?|[1-9][+-]?)")
RISKY_EVENT = re.compile(r"\b(pull_request_target|workflow_run)\b")
UNTRUSTED_EXPRESSION = re.compile(
    r"\$\{\{\s*(?:github\.head_ref\b|github\.event\."
    r"(?:pull_request\.(?:title|body)|issue\.(?:title|body)|comment\.body)\b)",
    re.I,
)
PR_REF = re.compile(r"\$\{\{\s*github\.(?:head_ref|event\.pull_request\.head\.)", re.I)

GUIDANCE = {
    "BROAD_WRITE_ALL": "List the minimum permissions for each job and check inherited defaults.",
    "PRIVILEGED_TRIGGER_REVIEW": "Review the trust boundary before using PR code or upstream artifacts.",
    "UNTRUSTED_EXPRESSION_REVIEW": "Pass event data as a quoted environment value outside the script source.",
    "UNTRUSTED_CHECKOUT_REF_REVIEW": "Verify the checked-out revision and isolate untrusted code from secrets.",
    "UNSAFE_PR_CHECKOUT_OPT_IN": "Review why this exception is needed and what privileges the job receives.",
    "MUTABLE_CONTAINER_REFERENCE": "Verify the publisher and pin the image by its SHA-256 digest.",
    "DYNAMIC_ACTION_REFERENCE": "Resolve the action to a reviewed, immutable reference.",
    "UNPINNED_ACTION": "Verify the upstream repository and pin the action to a full commit SHA.",
    "NO_EXPLICIT_PERMISSIONS_FOUND": "Check effective token scopes and declare least privilege explicitly.",
}


def _finding(code: str, path: str, line: int) -> dict[str, Any]:
    return {"code": code, "file": path, "line": line, "level": "REVIEW"}


def _without_comment(line: str) -> str:
    """Handle ordinary quoted hashes and whitespace-delimited YAML comments in one pass."""
    if "#" not in line:
        return line
    quote = ""
    escaped = False
    for index, char in enumerate(line):
        if escaped:
            escaped = False
        elif quote == '"' and char == "\\":
            escaped = True
        elif quote:
            if char == quote:
                quote = ""
        elif char in "'\"":
            quote = char
        elif char == "#" and (index == 0 or line[index - 1].isspace()):
            return line[:index].rstrip()
    return line


def _reference_rule(value: str) -> str | None:
    if "${{" in value:
        return "DYNAMIC_ACTION_REFERENCE"
    if value.startswith("./"):
        return None
    if value.startswith("docker://"):
        return None if DOCKER_DIGEST.fullmatch(value) else "MUTABLE_CONTAINER_REFERENCE"
    if "@" not in value or not SHA40.fullmatch(value.rsplit("@", 1)[-1]):
        return "UNPINNED_ACTION"
    return None


def review_text(path: str, text: str) -> list[dict[str, Any]]:
    """Inspect conventional block syntax. Preserve physical lines for manual review."""
    findings: list[dict[str, Any]] = []
    has_permissions = False
    run_indent = None
    event_indent = None
    for number, raw in enumerate(text.removeprefix("\ufeff").splitlines(), 1):
        stripped = raw.lstrip()
        if not stripped:
            continue
        indent = len(raw) - len(stripped)
        # A shell script can contain YAML-looking text. Actions still expands expressions.
        if run_indent is not None and indent > run_indent:
            if UNTRUSTED_EXPRESSION.search(raw):
                findings.append(_finding("UNTRUSTED_EXPRESSION_REVIEW", path, number))
            continue
        run_indent = None
        if stripped.startswith("#"):
            continue
        line = _without_comment(raw)
        if UNTRUSTED_EXPRESSION.search(line):
            findings.append(_finding("UNTRUSTED_EXPRESSION_REVIEW", path, number))
        if event_indent is not None:
            # Only a direct list under "on" contains events. Nested branch names do not.
            if indent < event_indent or not stripped.startswith("- "):
                event_indent = None
            elif ":" not in line:
                event = line.lstrip()[2:].strip().strip("'\"")
                if RISKY_EVENT.fullmatch(event):
                    findings.append(_finding("PRIVILEGED_TRIGGER_REVIEW", path, number))
                continue

        field = KEY_VALUE.match(line)
        if not field:
            continue
        key = field["key"]
        raw_value = field["value"].strip()
        value = raw_value.strip("'\"")
        rule = None
        if key == "run" and BLOCK_STYLE.fullmatch(raw_value):
            run_indent = field.start("quote")
        elif key == "permissions":
            has_permissions = True
            if value == "write-all":
                rule = "BROAD_WRITE_ALL"
        elif key == "on":
            if not raw_value:
                event_indent = indent
            if RISKY_EVENT.search(value):
                rule = "PRIVILEGED_TRIGGER_REVIEW"
        elif RISKY_EVENT.fullmatch(key):
            rule = "PRIVILEGED_TRIGGER_REVIEW"
        elif key == "ref" and PR_REF.search(value):
            rule = "UNTRUSTED_CHECKOUT_REF_REVIEW"
        elif key == "allow-unsafe-pr-checkout" and value.lower() == "true":
            rule = "UNSAFE_PR_CHECKOUT_OPT_IN"
        elif key == "uses":
            rule = _reference_rule(value)
        if rule:
            findings.append(_finding(rule, path, number))
    if not has_permissions:
        findings.append(_finding("NO_EXPLICIT_PERMISSIONS_FOUND", path, 0))
    return findings


def _is_link(path: Path) -> bool:
    # Windows junction detection is available in pathlib starting with Python 3.12.
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def audit_root(root: Path) -> tuple[dict[str, Any], int]:
    """Read direct workflow files only. Reject observed links before opening."""
    report: dict[str, Any] = {
        "tool": "maintainer-workflow-review", "version": "0.2.0",
        "method": "conservative textual heuristics; not YAML parsing or a safety certificate",
        "workflow_count": 0, "findings": [],
    }
    try:
        if _is_link(root) or not root.is_dir():
            return {**report, "outcome": "NOT_ASSESSED", "error": "INVALID_ROOT"}, 2
        base = root / ".github"
        folder = base / "workflows"
        if _is_link(base) or _is_link(folder):
            return {**report, "outcome": "NOT_ASSESSED", "error": "SYMLINK_DIRECTORY"}, 2
        if not folder.is_dir():
            return {**report, "outcome": "NOT_ASSESSED", "error": "NO_WORKFLOW_DIRECTORY"}, 2
        paths = []
        # scandir streams entries; Path.iterdir may eagerly materialize a directory.
        with os.scandir(folder) as entries:
            for count, entry in enumerate(entries, 1):
                if count > MAX_DIRECTORY_ENTRIES:
                    return {**report, "outcome": "NOT_ASSESSED", "error": "TOO_MANY_ENTRIES"}, 2
                path = folder / entry.name
                if path.suffix.lower() in {".yml", ".yaml"}:
                    paths.append(path)
                    if len(paths) > MAX_FILES:
                        return {**report, "outcome": "NOT_ASSESSED", "error": "TOO_MANY_FILES"}, 2
        if not paths:
            return {**report, "outcome": "NOT_ASSESSED", "error": "NO_WORKFLOWS"}, 2
        paths.sort(key=lambda path: path.name)
    except OSError:
        return {**report, "outcome": "NOT_ASSESSED", "error": "UNREADABLE_WORKFLOW_DIRECTORY"}, 2
    for path in paths:
        try:
            if _is_link(path) or not path.is_file():
                return {**report, "outcome": "NOT_ASSESSED", "error": "INVALID_WORKFLOW_ENTRY"}, 2
            if path.stat().st_size > MAX_FILE_BYTES:
                return {**report, "outcome": "NOT_ASSESSED", "error": "FILE_TOO_LARGE"}, 2
            # Bound the actual allocation even if the file grows after stat().
            with path.open("rb") as handle:
                payload = handle.read(MAX_FILE_BYTES + 1)
            if len(payload) > MAX_FILE_BYTES:
                return {**report, "outcome": "NOT_ASSESSED", "error": "FILE_TOO_LARGE"}, 2
            text = payload.decode("utf-8-sig", errors="strict")
        except (OSError, UnicodeDecodeError):
            return {**report, "outcome": "NOT_ASSESSED", "error": "UNREADABLE_WORKFLOW"}, 2
        if not any(line.strip() and not line.lstrip().startswith("#") for line in text.splitlines()):
            return {**report, "outcome": "NOT_ASSESSED", "error": "EMPTY_WORKFLOW"}, 2
        findings = review_text(f".github/workflows/{path.name}", text)
        if len(report["findings"]) + len(findings) > MAX_FINDINGS:
            return {**report, "outcome": "NOT_ASSESSED", "error": "TOO_MANY_FINDINGS"}, 2
        report["findings"].extend(findings)
        report["workflow_count"] += 1
    report["outcome"] = "REVIEW_REQUIRED" if report["findings"] else "NO_RULE_MATCHES"
    return report, (1 if report["findings"] else 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="local repository root (default: current directory)")
    parser.add_argument("--explain", action="store_true", help="Include review guidance for matched rules")
    args = parser.parse_args()
    result, status = audit_root(Path(args.root))
    if args.explain:
        codes = sorted({item["code"] for item in result["findings"]})
        result["guidance"] = {code: GUIDANCE[code] for code in codes}
    print(json.dumps(result, indent=2, sort_keys=True))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
