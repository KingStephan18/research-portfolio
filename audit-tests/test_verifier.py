# SPDX-License-Identifier: MIT
"""Verifier regressions use synthetic folders and stub only subprocess suites."""
from __future__ import annotations
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('portfolio_verifier', Path(__file__).resolve().parents[1] / 'verify.py')
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)

class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for folder in ['evidence-ledger', 'permission-boundary']:
            (self.root / folder).mkdir()
            (self.root / folder / 'results.json').write_text('{}', encoding='utf-8')
        (self.root / 'sample.txt').write_text('public fixture', encoding='utf-8')
        self.manifest = self.root / 'SHA256SUMS.txt'
        self.lines = [hashlib.sha256(p.read_bytes()).hexdigest() + '  ' + p.relative_to(self.root).as_posix()
                      for p in sorted(self.root.rglob('*')) if p.is_file()]
        self.manifest.write_text('\n'.join(self.lines) + '\n', encoding='utf-8')

    def invoke(self, error=None):
        stream = io.StringIO()
        success = subprocess.CompletedProcess([], 0, stdout='{}', stderr='synthetic suite stub')
        with patch.object(mod, 'ROOT', self.root), patch.object(mod, 'run', return_value=success, side_effect=error), redirect_stdout(stream):
            try:
                status = mod.main()
            except (ValueError, OSError, subprocess.SubprocessError):
                self.fail('verifier must fail cleanly, not raise')
        return status, stream.getvalue()

    def test_valid_complete_manifest_passes(self):
        self.assertEqual(self.invoke()[0], 0)

    def test_bad_inventory_stops_before_subprocesses(self):
        (self.root / "sample.txt").write_text("changed", encoding="utf-8")
        with patch.object(mod, "ROOT", self.root), patch.object(mod, "run") as run:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mod.main([]), 1)
        run.assert_not_called()

    def test_manifest_only_launches_no_tests(self):
        with patch.object(mod, "ROOT", self.root), patch.object(mod, "run") as run:
            with redirect_stdout(io.StringIO()):
                self.assertEqual(mod.main(["--manifest-only"]), 0)
        run.assert_not_called()

    def test_modified_artifact_during_suite_fails_final_recheck(self):
        def mutate(command):
            (self.root / "sample.txt").write_text("different", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, stdout="{}", stderr="")

        with patch.object(mod, "ROOT", self.root), patch.object(mod, "run", side_effect=mutate):
            stream = io.StringIO()
            with redirect_stdout(stream):
                self.assertEqual(mod.main(), 1)
        self.assertIn("hash mismatch: sample.txt", stream.getvalue())

    def test_ignored_environment_directory_is_outside_draft_and_check(self):
        local = self.root / ".env.d"
        local.mkdir()
        (local / "local-only.txt").write_text("fixture", encoding="utf-8")
        self.assertFalse(mod._safe_name(".env.d/local-only.txt"))
        output = io.BytesIO()
        with patch.object(mod.sys, "stdout", buffer=output):
            self.assertEqual(mod.print_manifest(self.root), 0)
        self.assertNotIn(b"local-only.txt", output.getvalue())
        self.assertEqual(mod.check_manifest(self.root), (len(self.lines), []))

    def test_git_pointer_file_is_not_a_release_artifact(self):
        (self.root / ".git").write_text("gitdir: local-placeholder", encoding="utf-8")
        self.assertEqual(mod.check_manifest(self.root), (len(self.lines), []))

    def test_draft_round_trip_includes_unicode_and_ignores_local_files(self):
        before = self.manifest.read_bytes()
        (self.root / "źródło.md").write_text("synthetic", encoding="utf-8")
        (self.root / ".env.local").write_text("private fixture", encoding="utf-8")
        output = io.BytesIO()
        with patch.object(mod, "ROOT", self.root), patch.object(mod.sys, "stdout", buffer=output):
            self.assertEqual(mod.main(["--print-manifest"]), 0)
        draft = output.getvalue()
        self.assertEqual(self.manifest.read_bytes(), before)
        self.assertNotIn(b".env.local", draft)
        self.assertNotIn(b"\r", draft)
        names = [line.split("  ", 1)[1] for line in draft.decode("utf-8").splitlines()]
        self.assertEqual(names, sorted(names))
        self.assertIn("źródło.md", names)
        self.manifest.write_bytes(draft)
        self.assertEqual(mod.check_manifest(self.root), (len(self.lines) + 1, []))

    def test_invalid_names_cannot_enter_draft(self):
        for name in (".", "..", "a/../b", "/x", "c:/x", ".git", "a\\b", "a\nb", "a\u2028b"):
            with self.subTest(name=name):
                self.assertFalse(mod._safe_name(name))

    def test_linked_directory_is_rejected_by_both_modes(self):
        try:
            (self.root / "alias").symlink_to(self.root / "evidence-ledger", target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("directory symlink creation unavailable")
        self.assertTrue(mod.check_manifest(self.root)[1])
        output = io.BytesIO()
        with patch.object(mod.sys, "stdout", buffer=output), redirect_stderr(io.StringIO()):
            self.assertEqual(mod.print_manifest(self.root), 1)
        self.assertEqual(output.getvalue(), b"")

    def test_empty_manifest_does_not_pass(self):
        self.manifest.write_text('', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

    def test_duplicate_entry_does_not_pass(self):
        self.manifest.write_text('\n'.join(self.lines + [self.lines[0]]) + '\n', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

    def test_unlisted_artifact_does_not_pass(self):
        (self.root / 'unlisted.py').write_text('# new public code\n', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

    def test_malformed_manifest_fails_cleanly(self):
        self.manifest.write_text('not-a-manifest-line\n', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

    def test_mismatched_hash_fails(self):
        (self.root / 'sample.txt').write_text('changed', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

    def test_missing_manifest_fails(self):
        self.manifest.unlink()
        status, text = self.invoke()
        self.assertEqual(status, 1)
        self.assertIn("OVERALL: FAIL", text)

    def test_manifest_symlink_is_rejected(self):
        copy = self.root / 'other-manifest.txt'
        copy.write_bytes(self.manifest.read_bytes())
        self.manifest.unlink()
        try:
            self.manifest.symlink_to(copy)
        except (OSError, NotImplementedError):
            self.skipTest('symlink creation unavailable')
        self.assertEqual(self.invoke()[0], 1)

    def test_timeout_fails_without_private_error_text(self):
        status, text = self.invoke(subprocess.TimeoutExpired('PRIVATE_COMMAND_SENTINEL', 60))
        self.assertEqual(status, 1)
        self.assertNotIn('PRIVATE_COMMAND_SENTINEL', text)

    def test_local_environment_and_venv_are_not_artifacts(self):
        (self.root / '.env').write_text('PRIVATE_FIXTURE_ONLY', encoding='utf-8')
        (self.root / '.venv').mkdir()
        (self.root / '.venv' / 'local.py').write_text('# local environment', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 0)

    def test_manifest_cannot_include_local_environment(self):
        local = self.root / '.env'
        local.write_text('PRIVATE_FIXTURE_ONLY', encoding='utf-8')
        self.manifest.write_text('\n'.join(self.lines + [hashlib.sha256(local.read_bytes()).hexdigest() + '  .env']) + '\n', encoding='utf-8')
        self.assertEqual(self.invoke()[0], 1)

if __name__ == '__main__':
    unittest.main()
