# Commit-review upgrade

The upgrade adds an evidence-bound schedule review application while preserving the original 120-trace study and its 42 sealed files. Publication status is recorded separately in the release evidence; a local build alone does not establish hosting.

The primary finite study evaluated 12,960 authored schedules. Direct and certificate atomic controls agree on all recorded states and decisions, each applying 9,356 authorized effects and no unauthorized effects. Cached preflight applies 8,128 unauthorized effects; the broader global-revision control withholds 3,898 opportunities despite current complete authority in its own state. These are established authorization tradeoffs in an authored simulation, not a new mechanism or a deployment safety rate. See experiments/commit-review-v2/FINDINGS.md and GAP.md for attribution and limits.

A separately registered bounded repair evaluation checks 11 authored examples with an exhaustive independent permutation oracle. Search preserves the fixed past and can only reorder existing future events; it cannot invent authority, extend expiry or undo past effects. Six examples have a safe continuation, three do not, one has an unsafe past effect and one target already committed. No human task-utility result is established.

The browser application compares all four policies, explains current authority, supports edited event orders and minimum-swap continuation search, and exports exact reviews with evidence digests and optional notes. The browser model matches all 311,040 saved primary event transitions and all 11 saved repair receipts. The certificate view is restricted to the registered, initially authentic, complete-claim domain; it is not an arbitrary-certificate verifier.

## Local build

Python 3.11+ and Node.js are required. The first primary raw log is retained locally and intentionally not published; the builder requires it for exact saved-output parity. It never reruns the scored study.

```sh
python scripts/build_upgrade_site.py --output /absolute/path/to/a/new/preview
python scripts/verify_upgrade_release.py --site /absolute/path/to/a/new/preview
python -m http.server 8798 --bind 127.0.0.1 --directory /absolute/path/to/a/new/preview
```

A fresh checkout can inspect the frozen protocols, controls, independent references and saved small validation reports. Reproduction of the deterministic primary study must use a fresh output directory and is a separate execution, never a replacement for the first receipt. Follow the frozen protocol rather than invoking reproduction as a website build.

The release verifier checks frozen source bindings, the saved primary report digest, independent repair validation, browser parity coverage and source digests, exact public data, original baseline copies and the complete runtime manifest. It does not re-evaluate the unpublished raw primary log during deployment. Negative checks reject a missing runtime file, an altered runtime with a matching edited manifest, and an unlisted nested receipt.

## Current QA boundary

Native checks cover core replay, finite completion and pause, invalid schedule recovery, all eleven example selections through the private regression control, note save/remove/undo, actual JSON and static HTML exports, source apply/save and edit cancellation, light/dark views, and 200% text on phone. The first enlarged-text check exposed horizontal overflow; minimum grid widths were corrected. The first expanded axe check exposed a nested landmark and a focus timing defect in newly generated receipts; both were corrected, with the first reports retained.

The corrected whole-document expanded checks in light and dark themes report zero violations in the application. Installed browser-extension violations remain separate. Contrast and extension-frame incompletes remain visible; actual screen-reader speech and OS reduced-motion testing are not established. This is not accessibility certification.

The default reading page measures about 1,170 CSS px on a 1200px-wide viewport and 1,468px on a 390px-wide viewport. The primary action ends at about 478px and 605px respectively. The phone toolbar collapses to a separate Tools control so it does not cover that action. Detailed methods, full tables and provenance expand on demand.

Native source-integrity loading, skip-link focus, Markdown export, motion-off restart and receipt-copy feedback have been checked. Publication, exact-head CI, actual Pages-artifact and hosted-byte equality, and first official performance measurements remain separate delivery gates. No outreach was sent. Work was prepared with Codex assistance. Authored code and fixtures retain the repository MIT license; font licenses are preserved. Design guidance credits Unslop by Damir Sokolovsky, CC BY 4.0.

The first upgrade CI attempt stopped before deployment because Git had normalized the original timing CSV's CRLF bytes to LF in its stored blob. The sealed local CSV and Git blob contain identical rows and values. A targeted `.gitattributes` checkout rule restores the original sealed CRLF bytes on Linux and fresh clones; no timing data or experimental seal was changed. The first failed run remains part of the release evidence.
