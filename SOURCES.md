# Method and platform references

## Maintenance references checked 12/16/2026

- The [Agent Skills specification](https://agentskills.io/specification) and [Codex skills guide](https://developers.openai.com/codex/skills/) inform the skill's name, description, metadata and use boundaries. The [procedure](skills/evidence-led-research/SKILL.md) uses [synthetic ledger data](evidence-ledger/claims.json).
- The [OWASP transaction authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html) informs the changed-revision example. The example stops at a policy decision.
- GitHub documents [secure use of Actions](https://docs.github.com/en/actions/reference/security/secure-use), [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) and [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability). The [verification run](https://github.com/KingStephan18/research-portfolio/actions/runs/48105241710) and [Pages run](https://github.com/KingStephan18/research-portfolio/actions/runs/48105238748) concern the [12/08 source](https://github.com/KingStephan18/research-portfolio/commit/436314bc1504119dbc56cf0f7d9bd62332563d48).
- W3C explains [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [visible focus when content overlaps](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html). See [actual checks and gaps](ACCESSIBILITY.md).
- Python documents [junction detection in pathlib](https://docs.python.org/3/library/pathlib.html#pathlib.Path.is_junction). Microsoft documents [native output redirection in PowerShell](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_redirection#redirecting-output-from-native-commands), relevant when saving a manifest draft.

## Edition 4.2 references

Checked for this edition on 09/26/2026. These are external reference points, not clients, endorsements or evidence that a work sample was independently validated.

1. Board for Certification of Genealogists — Ethics and Standards; the published Genealogical Proof Standard framework. https://www.bcgcertification.org/ethics-standards
2. FamilyTreeDNA — Y-DNA Match Levels; shared paternal ancestry can precede a recent genealogical timeframe. https://help.familytreedna.com/hc/en-us/articles/14771615147407-Y-DNA-Match-Levels
3. GitHub — Managing your profile README; a nonempty root README in a public repository matching the username is displayed on the profile. https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
4. GitHub — Configuring a publishing source for GitHub Pages. https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

The original teaching datasets in Evidence Ledger, Permission Boundary Lab and the namesake exercise are synthetic. The separately dated cybersecurity research pages discuss real public advisories, with attribution. General method references do not authenticate the invented records or establish a family relationship.

5. OWASP — Authorization Cheat Sheet; least privilege, default denial, per-request checks, server-side enforcement and authorization tests. https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
6. Python 3.13 documentation — JSON; duplicate object names and non-finite values are accepted by default, and decoding hooks permit stricter handling. https://docs.python.org/3.13/library/json.html

References 5–6 were read for edition 2 on 09/26/2026. They describe design principles and parser behavior, not independent verification of this portfolio.

## Cybersecurity research extension — checked 10/21/2026

7. ENISA, *Threat Landscape 2026* (published 09/22/2026): EU threat landscape, interdependencies, ransomware, DDoS and espionage. https://www.enisa.europa.eu/publications/enisa-threat-landscape-2026
8. OpenSSF, *Maintainers’ Guide: Securing CI/CD Pipelines After the tj-actions and reviewdog Supply Chain Attacks* (06/11/2025): observed compromise chain and CI hardening. https://openssf.org/blog/2025/06/11/maintainers-guide-securing-ci-cd-pipelines-after-the-tj-actions-and-reviewdog-supply-chain-attacks/
9. GitHub Docs, *Secure use reference*: risks of privileged PR triggers, script injection and third-party action dependencies. https://docs.github.com/en/actions/reference/security/secure-use
10. CISA/ESF, *Securing the Software Supply Chain: Recommended Practices for Managing OSS and SBOMs*: ecosystem dependency and inventory management guidance. https://www.cisa.gov/sites/default/files/2024-08/ESF_SECURING_THE_SOFTWARE_SUPPLY_CHAIN%20RECOMMENDED%20PRACTICES%20FOR%20MANAGING%20OPEN%20SOURCE%20SOFTWARE%20AND%20SOFTWARE%20BILL%20OF%20MATERIALS_508.pdf

References are threat-context and design sources, not endorsements of the sample or third-party validation.

## Current security-research sources — rechecked 10/24/2026

11. PHP project, security advisory of 10/21 and session upload-progress notice of 10/23. https://www.php.net/archive/2026.php
12. Node.js project, *Wednesday, October 21, 2026 Security Releases*. https://nodejs.org/en/blog/vulnerability/october-2026-security-releases
13. OpenAI, *Codex for Open Source*: program description, not evidence of selection of this project. https://openai.com/form/codex-for-oss/

The public [research overview](security-research/README.md) distinguishes upstream disclosures from original research candidates. The [10/24 audit](security-research/AUDIT_2026-10-24.md) reports repository checks, not a new third-party vulnerability discovery. Earlier references retain their original review dates; they were not all refreshed in this audit.

## CI supply-chain source references — 11/14/2026

The local candidate `.github/workflows/verify.yml` uses full pinned commits checked against the first-party GitHub API:

- `actions/checkout` v7.0.1 → `3d3c42e5aac5ba805825da76410c181273ba90b1`: https://api.github.com/repos/actions/checkout/git/ref/tags/v7.0.1
- `actions/setup-python` v7.1.0 → `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`: https://api.github.com/repos/actions/setup-python/git/ref/tags/v7.1.0

Pins constrain action revisions. Publisher, runner and source trust require separate review. No CI run had been observed at the 11/14/2026 checkpoint.

## Licensing source references — 11/14/2026

- SPDX MIT standard text: https://spdx.org/licenses/MIT
- GitHub's license guidance: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository
- REUSE per-file licensing guidance: https://reuse.software/spec/

These are reference materials, not external legal certification.
