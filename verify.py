#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run local samples, reproduce fixtures, and verify complete artifact integrity."""
from __future__ import annotations
import argparse
from collections.abc import Sequence
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST_NAME = 'SHA256SUMS.txt'
MAX_MANIFEST_BYTES = 1_000_000
IGNORED_DIRS = frozenset({'.git', '__pycache__', '.venv'})


def ignored_file(name: str) -> bool:
    """Match the .gitignore patterns that apply to both files and directories."""
    return (name in {'.env', '.DS_Store', 'Thumbs.db'} or name.startswith('.env.')
            or name.endswith(('.pyc', '.pyo', '.pyd')))


def run(command: list[str]) -> subprocess.CompletedProcess:
    # Use UTF-8 mode for subprocesses and nested CLI tests on Windows,
    # regardless of the console's legacy code page (for example cp1252).
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUTF8': '1'}
    return subprocess.run([sys.executable, *command], cwd=ROOT,
                          capture_output=True, text=True, encoding='utf-8',
                          timeout=60, env=env)


def _safe_name(name: str) -> bool:
    path = PurePosixPath(name)
    return (
        bool(path.parts) and not path.is_absolute() and ".." not in path.parts
        and path.as_posix() == name and "\\" not in name and ":" not in name
        and name != MANIFEST_NAME and not IGNORED_DIRS.intersection(path.parts)
        and not any(ignored_file(part) for part in path.parts)
        and not any(ord(char) < 32 for char in name)
        and name.splitlines() == [name]
    )


def _is_link(path: Path) -> bool:
    # Path.is_junction is available only since Python 3.12.
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def _inventory(root: Path, expected: set[str] | None = None) -> tuple[dict[str, str], list[str]]:
    """Read each eligible regular file once and refuse ambiguous inventory entries."""
    hashes: dict[str, str] = {}
    errors: list[str] = []

    def on_walk_error(_error: OSError) -> None:
        errors.append("unable to enumerate artifact inventory")

    try:
        for folder, directories, filenames in os.walk(root, followlinks=False, onerror=on_walk_error):
            kept = []
            for name in directories:
                if name in IGNORED_DIRS or ignored_file(name):
                    continue
                if _is_link(Path(folder) / name):
                    errors.append("linked directory in artifact inventory")
                else:
                    kept.append(name)
            directories[:] = sorted(kept)
            for name in sorted(filenames):
                if ignored_file(name):
                    continue
                path = Path(folder) / name
                relative = path.relative_to(root).as_posix()
                # Git linked worktrees store their repository pointer in a regular file.
                if relative in {MANIFEST_NAME, ".git"}:
                    continue
                if not _safe_name(relative):
                    errors.append("unsafe or noncanonical inventory path")
                    continue
                if _is_link(path) or not path.is_file():
                    errors.append("non-regular artifact in inventory")
                    continue
                if expected is not None and relative not in expected:
                    errors.append("artifact inventory contains unlisted files")
                    continue
                digest = hashlib.sha256()
                with path.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(1_048_576), b""):
                        digest.update(chunk)
                hashes[relative] = digest.hexdigest()
    except OSError:
        errors.append("unable to read artifact inventory")
    return hashes, errors


def print_manifest(root: Path) -> int:
    """Emit a draft for review. Never replace the reference file in place."""
    hashes, errors = _inventory(root)
    if errors or not hashes:
        print("Cannot build a manifest from an empty or invalid inventory.", file=sys.stderr)
        return 1
    try:
        draft = "".join(f"{hashes[name]}  {name}\n" for name in sorted(hashes)).encode("utf-8")
    except UnicodeError:
        print("Inventory contains an unsupported file name.", file=sys.stderr)
        return 1
    if len(draft) > MAX_MANIFEST_BYTES:
        print("Manifest exceeds size limit.", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(draft)
    return 0


def check_manifest(root: Path) -> tuple[int, list[str]]:
    """Check syntax, canonical paths, uniqueness, complete coverage and hashes."""
    errors: list[str] = []
    manifest = root / MANIFEST_NAME
    try:
        if _is_link(manifest) or not manifest.is_file():
            return 0, ["missing or invalid manifest"]
        with manifest.open("rb") as handle:
            raw = handle.read(MAX_MANIFEST_BYTES + 1)
        if len(raw) > MAX_MANIFEST_BYTES:
            return 0, ["manifest exceeds size limit"]
        lines = raw.decode("utf-8").splitlines()
    except (OSError, UnicodeError):
        return 0, ["unreadable manifest"]
    entries: dict[str, str] = {}
    for line in lines:
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            errors.append("malformed manifest entry")
            continue
        digest, name = match.groups()
        if not _safe_name(name):
            errors.append("unsafe or noncanonical manifest entry")
            continue
        if name in entries:
            errors.append("duplicate manifest entry")
            continue
        entries[name] = digest
    if not entries:
        errors.append("manifest has no valid entries")
    if errors:
        return len(entries), errors

    actual, inventory_errors = _inventory(root, set(entries))
    errors.extend(inventory_errors)
    for name in sorted(entries.keys() & actual.keys()):
        if entries[name] != actual[name]:
            errors.append("hash mismatch: " + name)
    if entries.keys() - actual.keys():
        errors.append("manifest references missing artifacts")
    return len(entries), errors


def main(argv: Sequence[str] = ()) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--manifest-only", action="store_true", help="Check integrity without running samples or tests")
    modes.add_argument("--print-manifest", action="store_true", help="Print a draft SHA-256 inventory to stdout")
    args = parser.parse_args(argv)
    if args.print_manifest:
        return print_manifest(ROOT)

    count, failures = check_manifest(ROOT)
    print(f"Manifest entries checked: {count}")
    if failures or args.manifest_only:
        for failure in failures:
            print(" - " + failure)
        print("Integrity: " + ("FAIL" if failures else "PASS"))
        if not args.manifest_only:
            print("OVERALL: FAIL")
        return int(bool(failures))
    for folder in ['evidence-ledger', 'permission-boundary', 'maintainer-security', 'audit-tests']:
        try:
            result = run(['-m', 'unittest', 'discover', '-s', folder, '-v'])
        except (OSError, UnicodeError, subprocess.SubprocessError):
            print(folder + ': FAIL (test process unavailable or timed out)')
            failures.append(folder)
            continue
        print(folder + ': ' + ('PASS' if result.returncode == 0 else 'FAIL'))
        print(result.stderr.strip())
        if result.returncode:
            failures.append(folder)
    for command, dest in [(['evidence-ledger/ledger.py', 'evidence-ledger/claims.json'], 'evidence-ledger/results.json'),
                          (['permission-boundary/run_lab.py'], 'permission-boundary/results.json')]:
        try:
            result = run(command)
            match = result.returncode == 0 and result.stdout.encode('utf-8') == (ROOT / dest).read_bytes()
        except (OSError, UnicodeError, subprocess.SubprocessError):
            match = False
        print('Reproduce ' + dest + ': ' + ('PASS' if match else 'FAIL'))
        if not match:
            failures.append(dest)
    # Recheck after the suite to catch accidental changes to covered files.
    _, integrity_errors = check_manifest(ROOT)
    failures.extend(integrity_errors)
    print('OVERALL: ' + ('FAIL' if failures else 'PASS'))
    for failure in failures:
        print(' - ' + failure)
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
