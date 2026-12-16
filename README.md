# Stephan Szwaj · Research portfolio

I investigate systems, evidence and human identity. Cybersecurity is my technical priority. This repository brings together three offline Python tools, an evidence-led research method, and my screen development work.

[Portfolio website](https://kingstephan18.github.io/research-portfolio/) · [Verification](VALIDATION.md) · [Contributing](CONTRIBUTING.md) · [Report a security concern](SECURITY.md) · [License scope](LICENSING.md)

## Choose a tool

- **[Maintainer Workflow Review](maintainer-security/README.md)** flags selected lines in GitHub Actions files. Its textual rules can miss problems and flag harmless code.
- **[Permission Boundary Lab](permission-boundary/README.md)** checks whether a synthetic request has a matching grant and approval. The guard has no executor or authentication service.
- **[Evidence Ledger](evidence-ledger/README.md)** follows claims back to their declared origins and highlights conflicting records. A human judges the evidence.

## Run locally

Clone the public repository and record the commit. The tools use only the standard library and target Python 3.10+ syntax. Use a maintained Python release. Substitute `python3` where appropriate.

```sh
git clone https://github.com/KingStephan18/research-portfolio.git
cd research-portfolio
git rev-parse HEAD
```

Review the code before running it. Run the following commands at the repository root in an isolated environment. No GitHub token or package installation is required.

```sh
python verify.py --manifest-only
python maintainer-security/workflow_review.py --explain .
python permission-boundary/run_lab.py
python evidence-ledger/ledger.py --explain evidence-ledger/claims.json
```

- **Workflow review** prints JSON. Exit `0` means no selected rule matched, `1` requests review and `2` means the input could not be fully assessed. Replace `.` with a stable local checkout you are authorized to review. [Threat model](maintainer-security/THREAT_MODEL.md)
- **Permission lab** reports decisions for [24 fixed scenarios](permission-boundary/scenarios.json). Compare P15, where the proposal claims approval, with P16, where a trusted approval is supplied separately. Then try the [revision-bound example](permission-boundary/README.md#bind-approval-to-a-revision).
- **Evidence ledger** shows why two accounts of job J-104 count as one supporting origin. Compare C01 with C02, where the records disagree. [Worked example](case-studies/evidence-ledger.md)

Run `python verify.py` for integrity checks, all four test suites and byte comparisons with the two committed result files. Inspect unfamiliar code before execution and isolate it from credentials, networks and sensitive files. An in-tree manifest checks consistency with the included list. Establish provenance separately. [Validation history](VALIDATION.md) · [GitHub Actions](https://github.com/KingStephan18/research-portfolio/actions) · [Change notes](RELEASE_NOTES.md)

## Research and technical samples

- The [evidence-led research skill](skills/evidence-led-research/SKILL.md) is a self-contained Markdown procedure. Try its maintainer example with the ledger data above. Record the claim, evidence, challenge, judgment and next check. No agent installation or model call is needed to work through it. The [research method](methodology/research-method.md) explains the reasoning behind it.
- [Cybersecurity research log](security-research/README.md) records independent research and dated reviews of upstream PHP and Node.js advisories. The original disclosures belong to the upstream researchers. [Sources](SOURCES.md)
- [The authorization experiment](case-studies/permission-boundary.md) compares a deliberately incomplete baseline with a guarded decision. Its counts apply to the authored matrix only.
- [Same name, different people](case-studies/same-name.md) uses six fictional records to examine competing identity hypotheses.

I direct CYBERSECURITY — INTELLIGENCE & RESPONSE, an independent research project. I use OpenAI tools for analysis, development, editing and testing. The tools are teaching and review aids with documented limits. I submitted this repository with my Codex for Open Source application on 10/21/2026. Its outcome is unconfirmed. [Contributions and provenance](CONTRIBUTIONS.md) · [10/24/2026 audit](security-research/AUDIT_2026-10-24.md) · [11/14/2026 audit](security-research/AUDIT_2026-11-14.md)

## Screen development material

[The Quiet Stage](acting/profile.md) presents my self-directed screen practice. [South Bank, After Hours](acting/south-bank-after-hours.md) is a non-verbal performance study. [Casework: Unknown](acting/casework-unknown.md) is a paranormal comedy concept. [FRAME 17](case-studies/frame-17.md) is a separate AI-assisted, unproduced fiction concept. These are development materials. [Screen portfolio PDF](acting/Stephan_Szwaj_Screen_Portfolio.pdf) · [Screen provenance](acting/PROVENANCE.md)

## Reuse and archives

The [MIT License](LICENSE) applies only to [24 named technical files](LICENSING.md). Check each path before reuse. The research skill, creative work, site design and other unlisted content fall outside that grant.

The website retains its edition 4.2 downloads from 09/26/2026. Use the repository source for maintained code and tests. [Accessibility](ACCESSIBILITY.md) · [GitHub profile](https://github.com/KingStephan18)
