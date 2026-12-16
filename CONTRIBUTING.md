# Contributing to the technical samples

For security-sensitive material, follow [private reporting guidance](SECURITY.md). For an accessibility barrier, follow [the accessibility statement](ACCESSIBILITY.md#reporting-an-accessibility-barrier).

## Prepare a focused change

- Start from the current `main` branch and record the commit you tested. Keep each change focused on one observable behavior.
- Include a minimal synthetic example, the expected result and the result you actually observed. Describe changes to exit codes, JSON fields or file limits explicitly.
- Keep the Python tools usable offline with the standard library. Use a disposable, unprivileged environment without credentials or network access for unfamiliar code. Inspect changes to the verifier, tests and workflows before running them.
- Use only material you can share publicly. Cite upstream work, disclose material AI assistance, and identify any manual labels or assumptions. Never paste private workflow contents or account data into public issues.
- Check the [file-by-file license scope](LICENSING.md) and [contribution history](CONTRIBUTIONS.md). Flag any new files for a rights decision. Preserve historical audits and the archived website downloads.

## Reproduce the change

From the repository root, run the affected tests first. A workflow review change uses the following command.

```sh
python -m unittest discover -s maintainer-security -v
```

The other suite directories are `permission-boundary`, `evidence-ledger` and `audit-tests`. For changes to the website, also check keyboard navigation, narrow layouts, access without JavaScript and download integrity.

After reviewing every changed path, follow [the manifest procedure](VALIDATION.md#updating-the-manifest). Keep local logs, draft manifests, and generated reports outside the checkout. Finish with the full verification and Git checks.

```sh
python verify.py
git diff --check
git status --short
```

Report the interpreter, platform, exact commands, test totals, skips, failures and remaining gaps. Explain how to undo the change. A local pass covers only the tested environment. The GitHub workflow records its own result for each commit.
