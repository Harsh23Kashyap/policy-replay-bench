# Policy Replay Bench UI review

Reviewed locally on 28 November 2026 with the UI and clean-slop guidance. The application uses a paper/ink/amber state-machine workbench, distinct from the earlier retrieval and contract explorers. Replay and evidence inspection carry the main interaction; method details remain expandable.

## Observed browser checks

- Desktop document at 1440px: opening layout, workbench, family navigation, case switching, legal/violation pair, previous/next, play/pause, automatic end, restart, JSON disclosure, state details, results table and all method disclosures.
- Search: populated results, no-results message, clear search and focus return.
- Early stop: the composed future-approval case rejects event 3 and displays later events as unreached. It does not animate them as admitted actions.
- Keyboard: Tab reaches the case selector and Enter activates it. Native buttons, input, details and dialog retain their semantics. Focus styles are visible.
- Actual document viewports of 390px and 768px in a same-origin development iframe. Initial 390px document overflow of 1902px came from the grid's min-content sizing. After adding `min-width:0` to grid children, document widths were exactly 390px and 768px. A separate parent-agent IAB check also confirmed the 390px document fits.
- Required floating page tools: larger/smaller text, edit mode, Source Content/Styles, Apply, Back, Save and Cancel. Playback still works after Save and Cancel restore the page. Source editor's native-dialog default sizing was corrected to fill the viewport.
- Actual toolbar scaling to 200%: large-type layout active, no document overflow at desktop and at 390px. Restored 100% afterwards. Supplemental 200% HTML-text harness at 768px also retained a 768px document width.
- Browser console: no warnings or errors observed in the tested main page. No model, tool or external runtime API is called.

The Chrome viewport override did not change the actual viewport, so it was not counted as a successful responsive test. The iframe test reports its own inner document dimensions. Screenshots and raw axe outputs are private QA evidence outside the public build; no screenshots are in the GitHub Pages allowlist.

## Accessibility

Axe-core 4.10.3, WCAG 2 A/AA, WCAG 2.1 AA and best-practice tags: final normal page with editor infrastructure had **0 violations, 42 passing checks**. The audit used no exclusions. Two findings were corrected earlier: a nested complementary landmark and an unnamed-role container using aria-label. The case count now announces search updates, family buttons include spacing in their names, and the replay announces a short step summary.

Axe left 44 color-contrast nodes for manual review, largely SVG labels, symbols and items clipped by the scroll selector. Primary text contrast is 15.10:1 for ink on paper, 5.49:1 for muted text on paper, and 9.48:1 for the workbench's secondary text on ink. The two chart marks have 3.66:1 and 5.44:1 contrast against paper. Source-editor inactive tabs were lightened; decorative source line numbers are hidden from the accessibility tree. Charts also have a descriptive accessible name and an exact data table. No general WCAG certification is claimed.

This pass used the browser accessibility tree and keyboard controls. A full live VoiceOver session, every formatting command and every assistive technology/browser combination were not tested. Source-editor typography and scroll contrast still warrant manual inspection if that utility is expanded.

## Motion and performance

The only persistent scene animation is a small evidence-route signal. Replay begins on user request, supports pause, and respects the motion toggle and reduced-motion media query. Reduced motion has a CSS fallback and disables auto-play in code; an OS-level reduced-motion toggle was not exercised during this browser pass.

The static production allowlist is approximately 423 KB uncompressed and 78 KB when each asset is gzip-compressed for a size estimate. It has no external runtime dependencies, no analytics and self-hosted fonts. The asset audit is separate from the later official PageSpeed Insights laboratory run: mobile 98/100/100/100 and desktop 100/100/100/100 for performance/accessibility/best-practices/SEO. Those reports, throttling conditions and metrics are linked in DELIVERY.md. No real-user field Core Web Vitals claim is made.

## Remaining delivery checks

The website was built and inspected locally, then published to GitHub Pages and checked through the hosted UI. Exact deployment and official PageSpeed evidence are recorded in DELIVERY.md. The public build excludes the local paper/text reading copies, all QA harnesses and private portfolio records.
