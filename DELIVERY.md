# Public delivery record

The independent study and static application are published at [Policy Replay Bench](https://harsh23kashyap.github.io/policy-replay-bench/) with [source and recorded results on GitHub](https://github.com/Harsh23Kashyap/policy-replay-bench).

The browser and performance checks below apply to implementation commit `b314f82b789f2b99cb657224c888944449b8dc33`. Its [GitHub Actions run 46070798514](https://github.com/Harsh23Kashyap/policy-replay-bench/actions/runs/46070798514) completed successfully, including 15 tests, validation of all 240 saved monitor replays, JavaScript syntax, static build and Pages deployment. The original performance report is retained for that measured implementation. Later shared-utility fixes are recorded below; their performance was not remeasured, and the research outputs and timings are unchanged.

## Published commits

| Commit | Change |
|---|---|
| `2d48af2` | Authored policies, fixtures, monitor and separate oracle |
| `2beea40` | Actual CPU evaluation, validation and bounded findings |
| `0ba072f` | Interactive application, evidence views, charts and editing/text tools |
| `80ebdf6` | Static Pages workflow and public project documentation |
| `b314f82` | Reviewed signed-floating-zero correction, explicit amendment and full-suite rerun |
| `33f10d7` | Wrapped source header at 390 px / 200% |
| `88129b3` | Scoped 44 px utility controls and nonshrinking 14 px icons |
| `76b747c` | Bound editor/download CSS to the explicit owned stylesheet |
| `330ef1d` | Explicit utility accessible labels |

The public source uses the owner's GitHub no-reply identity. Authored code is MIT licensed; fonts retain their OFL licenses. Local paper/text copies, the upstream release-notice copy, screenshots and development harnesses are excluded. No portfolio tracker, application email or resume is published.

The shared-utility implementation at `330ef1d55f6b45bd2269ad2d56417014499e4505` passed [CI/Pages run 46076590785](https://github.com/Harsh23Kashyap/policy-replay-bench/actions/runs/46076590785). CUA confirmed narrow/enlarged header bounds, nonzero icons, Styles ownership and Apply/Save restoring trace controls. These later checks do not replace the historical PSI measurement.

## Hosted application checks

The published page loads and displays the current corrected-run timings (event order p50 5.46 μs, bound p50 9.42 μs). On `payload-01-violation`, the order gate allows the changed file path and the bound gate blocks it. Switching to its legal pair allows both gates. Event JSON and exact results/timing disclosures work. The inspected hosted console reports no warnings or errors.

Local browser checks covered all control types, search/empty/reset, six family filters, early stopping, playback, native details and keyboard activation. Actual 390px/768px document viewports and 200% text reflow are described in website/UI-REVIEW.md. A parent-agent IAB spot-check also confirmed the 390px opening and changed-path boundary. These checks are scoped examples, not proof that every browser or assistive technology behaves identically.

## Official PageSpeed Insights

Measured through the official PageSpeed Insights UI on 28 November 2026 at approximately 03:02 IST, using Google's Lighthouse 13.6.0 laboratory service:

| Device | Performance | Accessibility | Best practices | SEO | FCP | LCP | TBT | CLS | Speed Index |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Mobile report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-policy-replay-bench/4xj5spboxk2jb72pwvjsbg?form_factor=mobile) | 98 | 100 | 100 | 100 | 0.9 s | 0.9 s | 0 ms | 0 | 3.8 s |
| [Desktop report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-policy-replay-bench/4xj5spboxk2jb72pwvjsbg?form_factor=desktop) | 100 | 100 | 100 | 100 | 0.3 s | 0.3 s | 0 ms | 0.004 | 0.4 s |

Mobile uses an emulated Moto G Power and Slow 4G; desktop uses the service's desktop/custom-throttling setting. Both are initial-load single-page tests. No CrUX field data is available for this new site, and lab scores can vary. The service reports a cache-lifetime opportunity of 56 KiB: GitHub Pages serves the fonts and scripts with a 10-minute TTL. That item is unscored; the repository's static Pages configuration does not set response headers.

The automatic accessibility score does not replace manual review. The separate local axe run with page tools had zero violations and 44 manual contrast nodes. Keyboard/accessibility-tree checks were performed; a complete live VoiceOver session was not. See website/UI-REVIEW.md for these limits.

No outreach message was sent as part of publication.
