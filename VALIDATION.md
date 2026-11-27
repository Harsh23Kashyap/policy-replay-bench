# Validation record

## Research

Protocol and 120 authored trace fixtures were frozen before monitor evaluation. All variants remain in one family split. The independent relational oracle agrees with all 120 first-violation labels. The complete main-paper and appendix reading is documented in SOURCE_COVERAGE.md; the official repository has only its release notice at the checked revision.

The first evaluation produced 23/60 versus 60/60 violations caught, with 0/60 benign false blocks for either monitor. No authored label or fixture correction was needed after that run. The oracle agreement metadata was changed from a literal suite-size constant to a counter incremented only after successful comparisons. Both splits were rerun; decisions/counts remained identical. `results/first-run-summary.json` preserves the original summary. The current timing run is authoritative for the website; exact samples and machine metadata are saved.

`python3 validate.py` independently checks all 240 saved monitor replays against the current code, all 120 oracle/label comparisons, source-code/input hashes and summary arithmetic. No full Agent-C reproduction or published benchmark claim is made.

## Checks completed

- Fifteen unit/artifact tests pass, covering the frozen suite, grouped split, independent oracle, first faults/early stop, context scoping, JSON types, metadata separation, fresh state, unknown tools, actual saved output consistency, editor infrastructure and public build allowlist.
- `node --check website/app.js` passes.
- `python3 build_website.py` builds data from saved outputs and emits only index, application/data scripts, licensed fonts and .nojekyll in `website/dist`.
- A public-bundle test rejects private filesystem paths, portfolio tracker, resume, Gmail and development axe markers.
- Browser QA, accessibility-tree review, keyboard checks, exact responsive document widths and editor/text tools are recorded in `website/UI-REVIEW.md`.
- Final normal-page axe run with editor tools: no violations, 42 passing checks, 44 contrast nodes requiring manual review. Primary text/mark colors were checked numerically. A complete live VoiceOver session was not run. Official PageSpeed Insights laboratory results are recorded in DELIVERY.md.

## Corrections made

1. Fixed fixture helper default keyword collisions before any evaluation.
2. Replaced a redundant suite assertion with explicit count checks before evaluation.
3. Added an actual oracle-agreement counter, preserved the first summary and reran both splits without changing policies or fixtures.
4. Fixed mobile grid min-content overflow, landmark/name semantics and accessible family-name spacing.
5. Added the UI skill's full editing/text tools, listener restoration after edit/cancel, large-type layout and a native-dialog size override.
6. Fixed the development audit builder to append its script only at the final body tag, avoiding a second injection into the editor's downloadable HTML string.

7. Independent review found a signed floating-zero mismatch outside the authored suite. Amendment 01 records the correction, new numeric regression and unchanged full-suite rerun; the pre-review summary is preserved.

## Delivery status

Research, recorded results, tests, static build, local review, public repository publication, successful Pages deployment, hosted behavior checks and official PageSpeed Insights laboratory tests are complete for this bounded study. See DELIVERY.md for exact commit/run/report links and remaining manual gaps. No outreach was sent. No root professor tracker or other professor's research directory was edited.

Mobile editor follow-up, 28 November 2026: at a real 390px embedded document viewport and the page toolbar's 200% text setting, source-header groups wrap without shrinking. Observed button bounds were Content 32–158.2px, Styles 160.2–264.8px, Apply 32–132.2px and Back 140.2–230.4px. Back closed the dialog. Private screenshot: `analysis/gagandeep-qa-2026-11-28/source-header-390-200.jpg` in the portfolio workspace. This additive layout fix changes no research artifact or saved timing.

Utility icon follow-up: global button padding was shrinking fixed-width SVG controls. Scoped utility padding and 44px minimum targets preserve 14px SVGs; text controls retain automatic width. CUA verified the floating toolbar at 390px / 200% spans x129.73–374px, with all three SVGs 14px wide. Visible editor controls also remain inside x20–369.5px; Cancel exits edit mode. Private screenshot: `utility-icons-390-200.jpg`. No study or timing changes.

Owned stylesheet follow-up: the source editor now targets `#ui-page-styles` for snapshots, application and download. An existing browser extension had injected an earlier head style; selecting the first head style was therefore wrong. In direct Chrome CUA testing the Styles tab now contains exactly the owned 19,597-character stylesheet. Apply → Save → Next step still advances the replay to Step 1 / 2. Exported HTML preserves the stylesheet ID. Private screenshot: `owned-styles-applied.jpg`.

Utility controls with title labels also carry explicit matching `aria-label` attributes for icon-only button naming. Existing text button labels and behavior are preserved.
