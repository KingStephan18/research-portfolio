# Accessibility — Research Portfolio

Local source review updated 12/16/2026. The original statement dates from 11/23/2026.

**Owner:** Stephan Szwaj  
**Scope:** The [public research portfolio website](https://kingstephan18.github.io/research-portfolio/) and the user-facing documentation of [`KingStephan18/research-portfolio`](https://github.com/KingStephan18/research-portfolio).

## Commitment and goals

The portfolio aims to make research evidence, technical examples, and screen-development material understandable and usable by people with different input methods and assistive technologies. Accessibility is considered during changes to navigation, content, interactive controls, and downloadable materials.

This statement **does not claim conformance** with any Web Content Accessibility Guidelines (WCAG) level. A complete accessibility evaluation has not been documented.

## Local checks on 12/16/2026

The revised HTML ran in isolated Chromium 159 with reduced motion enabled. It used the local document without external requests. The checks covered 1440 × 1000, 1024 × 768, 768 × 1024, 390 × 844 and 320 × 760 CSS pixels. The widest and narrowest layouts also ran with JavaScript off.

- The page stayed within each viewport. The record comparison can scroll within its own region. When it needed horizontal scrolling, focusing the region and pressing Right Arrow moved it.
- The skip link moved focus to the main content. Automated Tab traversal found 40 stops on the initial page with JavaScript and 32 without. Each had a label and a visible outline in these checks. The test checked viewport position and whether another element covered the center of the focused control.
- Keyboard activation updated the work filters, all five claim states and the expandable sections. Without JavaScript, the first claim stays visible. Expand **Read the other four claims and results without JavaScript** to see the remaining cases.
- The first claim button's focus outline measured about 2.88 to 1 against the dark section before the change and 11.05 to 1 afterward, based on computed colors. The forced-colors test at 390 pixels also confirmed that selection adds an underline.

These are local browser observations. They cover selected interactions and one focus-color pairing. See the [W3C reflow guidance](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [focus guidance](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) for the broader criteria.

## Earlier source review

The repository's `index.html`, inspected on 11/23/2026, includes:

- A *Skip to content* link targeting the page's main area.
- Semantic `header`, `nav`, `main`, and `footer` landmarks, together with labelled navigation.
- Text alternatives for some decorative or explanatory elements, and header cells in at least one table.
- A CSS rule responding to the `prefers-reduced-motion` preference.

These are **source observations**, not proof that every interaction works with a screen reader or keyboard.

## Environments and evaluation status

The repository's `VALIDATION.md` reports a staged Chromium rendering review dated 10/24/2026 at desktop, tablet, and phone sizes, with no horizontal overflow or JavaScript errors in the tested views. That was a **responsive/browser check**, not an accessibility conformance assessment. It does not establish live-site or cross-browser conformance.

Remaining gaps include screen-reader behavior (NVDA, JAWS, VoiceOver and TalkBack), accessibility inside the downloadable PDF and ZIP files, actual download flows, full zoom and contrast coverage, other browser engines and external destinations. The local checks do not establish the behavior of a later deployment.

## Known barriers and limitations

The low-contrast claim focus outline was addressed in the local source. The comparison table can still require horizontal movement on narrow screens. Focus the table region and use the arrow keys to reach additional columns. The linked [synthetic records](sample-data/identity-case.json) also provide a text representation for readers who prefer it.

As barriers are verified, describe the affected task and environment, provide available workarounds, and link to documented remediation work. Do not describe an untested behavior as a confirmed defect.

## Reporting an accessibility barrier

**Report a barrier using [GitHub Issues](https://github.com/KingStephan18/research-portfolio/issues/new)** in this repository. GitHub Issues was enabled by the repository owner and verified through a fresh GitHub API read on 11/23/2026. If possible, begin the issue title with `Accessibility:` so the report is easy to locate. GitHub sign-in may be required to submit an issue.

Please describe the affected page or task, what happened and what you expected. Helpful but optional details include browser, device, operating system, input method and assistive technology. Public reports need no personal details, health information, screenshots or recordings. Keep credentials and other sensitive information out of public issues. For a security concern, follow the [reporting guidance](SECURITY.md).

The maintainer will review reports when possible, identify the affected experience, note verified limitations and workarounds, and track corrections through the appropriate issue. No guaranteed acknowledgement time, resolution time or continuous support coverage is claimed.

## Contributor and AI-agent expectations

For meaningful user-interface changes:

1. Preserve semantic structure, descriptive links, and labelled controls; avoid relying on color or spatial placement alone.
2. Check the affected task using keyboard-only navigation and, when relevant and feasible, a screen reader.
3. Inspect zoom/reflow, focus states, motion preferences, and responsive layouts.
4. Describe actual test environments, methods, dates, results, known gaps, and relevant workarounds. Do not equate automated linting or responsiveness with verified WCAG conformance.
5. Never invent completed testing or accessibility guarantees. Changes to external settings or publication require the owner's authorization.

## Ownership and maintenance

The repository owner maintains this statement. Revisit it when meaningful interface or accessibility-related changes occur, and retain dates and evidence for any verified claims. No guaranteed acknowledgement or remediation deadline has been established.

---

**Version and evidence:** Initial statement prepared 11/23/2026 from the current public source and its documented validation history. Source and test evidence should be updated whenever the affected implementation is independently evaluated. The repository’s `SHA256SUMS.txt` manifest covers this file for integrity checking; it does not certify accessibility.
