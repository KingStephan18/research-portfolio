# Reporting a security concern

Use a private channel for anything that could put a user, project or account at risk.

1. Open the [portfolio Security tab](https://github.com/KingStephan18/research-portfolio/security). If **Report a vulnerability** is available, use it to start a private report. GitHub may require sign-in. [GitHub's reporting instructions](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
2. If the private option is unavailable, you may [request a private contact route](https://github.com/KingStephan18/research-portfolio/issues/new) with only the words “Please provide a private security reporting channel.” That issue will be public. Withhold technical details until you can verify a private destination controlled by the maintainer.
3. For an issue in an upstream dependency or service, follow its own disclosure policy. Credit the original reporter and link a public advisory only after disclosure.

## What to include privately

Identify the affected component, commit, OS and Python version. Describe the expected and observed behavior, prerequisites and potential impact. A small synthetic fixture and a redacted result help reproduce the problem. Keep real credentials, personal records, operational logs and third-party data out of reports, attachments, forks and pull requests.

Use only local examples or systems you are authorized to test. If a credential was exposed, use the issuer's recovery and revocation process promptly.

## Scope and maintenance

This policy covers the portfolio tools, verification workflow, published guidance and website. The current default branch is the review target. Edition 4.2 downloads preserve earlier work for comparison. Use current source for fixes. There is no guaranteed response time, bounty or backport schedule.

A heuristic match, a missing result and a reproduced defect have different meanings. State which one you observed. See [the workflow threat model](maintainer-security/THREAT_MODEL.md) and [the authorization lab's assumptions](permission-boundary/README.md#threat-model-and-limits).
