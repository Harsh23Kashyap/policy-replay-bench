# Policy Replay Bench UI contract

A compact, responsive developer workbench for inspecting a fake local assistant's policy decisions. The signature is a large event rail that visibly carries each proposal to two different gates. Quiet method/results sections support the workbench. There is no generic card grid, decorative typing loop or live-agent claim.

Palette: ink #151d23, paper #f4f1e9, amber #f5bc72, mint #c3edcc, muted ink #56636a, rejected rose #a72d42. IBM Plex Mono headings and evidence; Libre Franklin body. Both fonts self-hosted with OFL licenses. A paper surface, deep ink workbench and amber step controls distinguish this from the two existing explorers.

Scale: body 16px/1.65, evidence 13px/1.65, headings clamp 38–76px. Spacing 4/8/12/16/24/32/48/72. Radius 3px controls and panels, one curved event connector. One clear accent action per control group. Full-width chart labels, no clipped text or fixed-height case rows.

Architecture: header → asymmetric introduction and replay schematic → workbench with six family tabs, searchable case pairs, legal/violation toggle and timeline controls → paired decision/evidence panels → family outcome chart + table → methodology/limitations in details. At narrow widths the selector precedes replay and comparison panels stack. Horizontally scrolling code/timeline regions are explicit; the page itself must fit.

Motion: user-triggered replay at 800ms intervals; stop/pause available; reduced motion disables auto-play and decorative movement. No automatic replay on load. Small SVG route pulse is decorative and stops with the motion button. All states, evidence and chart values also exist as text. Buttons have visible focus, native semantics and explicit names. Updates announce a short step status only. Search/no-results/reset states and disabled previous/next states must work.

Static assets use saved CPU results. No external analytics, libraries, API calls, private source tracker, email, resume, PDF or research text is bundled. Browser QA and deployment are separate gates, not inferred from building the files.
