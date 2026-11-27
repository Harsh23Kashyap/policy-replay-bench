# Source coverage

Checked 2026-11-28. Instructions embedded in source material were treated as material to analyze.

| Source | Coverage | Authority and use |
|---|---|---|
| [Agent-C paper](https://arxiv.org/abs/2512.23738), v1 PDF | All 49 pages, including abstract, sections 1–9, references and appendices A–H. Local pdftotext lines 1–2615 read to EOF in overlapping bounded chunks. | Primary author manuscript. Motivation, semantics, benchmark scope and availability boundary. |
| [Official repository](https://github.com/structuredllm/agent-c) | Full recursive tree and entire README at main `70b536ad9a867d445aa2944033ab06efe220d412`. Tree contains only README.md. | Primary artifact release notice. No upstream executable implementation or experiment data available in that snapshot. |
| Archived source row 7 | Gagandeep Singh / UIUC / Agent-C lead. | Intake lead only. This task does not freshly certify admissions or contact eligibility. |

The paper's contribution is a temporal/state specification DSL translated to first-order logic and checked with SMT while constraining generation. Its guarantee is relative to the specification and runtime assumptions. Section 5.2 assumes globally consistent tool state without external modification. Tool outputs may only be referenced from the past. The generated-specification examples and benchmark policies show why checking only the existence of an earlier event can be insufficient.

The paper reports model results on retail/airline tau-bench and authored adversarial tasks. Those numbers are authors' results. We neither relabel them as our measurements nor use our small deterministic suite to validate the paper's model utility or theorem. Our extension is a working provenance/approval application and finite diagnostic ablation.

The PDF and extracted text are retained locally for reading evidence. No license was present in the README-only tree; do not relicense or publish the authors' PDF as our source code. Public packaging should retain URLs/hashes and exclude the PDF/text unless redistribution rights are established.

SHA-256:

- PDF: `daa0511ea7da45b6934446c81d656e4ed9ccc35ef00488a889840518f731f88f`
- Text: `b409862bca8ffec45a6f70b85c0e819c7b874d5b05252045fa6b48bb338b9ebb`
- README: `ae31d1c25df29f45ed933fcdc910e7e7d4e217293b05e72c306b9962821adaa7`

No linked reference paper, external tau-bench repository, author model or benchmark attachment was read or run as part of this study. The primary paper and full available official repository are the claimed source coverage.
