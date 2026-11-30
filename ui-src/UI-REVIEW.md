# UI review

Audited 30 November 2026 against UI-SPEC.md. Native Chrome inspection covered desktop, 768px tablet, 390px phone, light/dark themes, and 200% text. Screenshots remain outside the repository. This is a local release-candidate review; hosted validation and performance are separate.

| Pillar | Score | Finding |
| --- | --- | --- |
| Copywriting | 3/4 | Opening states the atomic tie and scope beside the primary action. Exact condition labels remain technical and compressed in the 72-option selector. |
| Visuals | 3/4 | Asymmetric opening and the fixed/future event rail fit authorization review. The mechanism is visible after opening the workbench, rather than in the initial screen. |
| Color | 3/4 | Paper/ink/brass tokens, explicit dark theme and corrected selected-state colors. Automated SVG/other contrast incompletes remain manual gaps. |
| Typography | 3/4 | Local Franklin/Plex pairing, 14px supporting text and 200% scaling. Long native select values remain clipped inside their control; the full selected condition appears in wrapping review text. |
| Spacing | 3/4 | 4px spacing scale and repeated 44px controls. The six-event rail deliberately scrolls on phone, alongside a readable ordered list. |
| Experience design | 3/4 | Digest verification, retry, corrupt-note protection, query invalidation, safe repair refusal, finite/static playback, keyboard entry and editable-preview recovery checked. Actual screen-reader speech and OS reduced-motion settings remain unverified. |

Overall: 18/24. No unresolved task-blocking defect was observed in the exercised local flows. Scores are an internal design review, not usability measurements or accessibility certification.

Priority refinements: expand abbreviated condition labels if less technical readers become a target audience; complete actual speech and OS-motion checks; resolve the retained automated contrast incompletes with rendered-node evidence. These do not change the finite-study findings.

Corrected during native review: mobile toolbar overlap, enlarged-text grid overflow, nested landmark, asynchronous repair-receipt focus support, closed skip-link destination, selected fixed-event text, selected-button hover contrast, stale static-playback labels, and toolbar reachability after resize. The original reports and failed visual observations were retained privately.

Files reviewed: template.html, review.css, review-model.mjs, review-app.mjs, review-editor.html, review-editor.mjs, UI-SPEC.md; deterministic render and projection in scripts/build_upgrade_site.py. Public verification checks the saved reports, source digests, data projection, preserved baseline, and byte manifest. Browser parity matches all 311,040 saved transitions and 11 saved repair receipts.
