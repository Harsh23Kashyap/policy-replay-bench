# Amendment 01: signed floating zero

Recorded after the first authored-suite evaluation and peer review, before the final hosted QA, on 28 November 2026. The original PROTOCOL.md and 120 traces remain unchanged.

Read-only review found an out-of-suite representation mismatch: Python's recursive numeric equality treats floating `-0.0` and `0.0` as equal, while the monitor's JSON serialization produced different strings. The fixture suite contains no floating-zero case, so this did not change its recorded classifications. It is still a correctness issue in the monitor's declared JSON comparison behavior.

The implementation now canonicalizes either sign of floating zero to `0.0` before serializing. Integers and floats remain distinct types; object key order remains irrelevant; array order remains significant. New regression checks cover both zero signs in nested payloads and distinguish integer zero from floating zero. The oracle remains separately implemented with recursive typed equality.

This correction was not selected to improve the heldout score. All original 120 cases and both splits are rerun, with code/amendment hashes and fresh timing. The pre-review summary is preserved alongside the first run summary; prior raw timing is also available in the earlier Git commit. The three extra numeric regression scenarios are tests, not additional benchmark traces or newly independent validation data.
