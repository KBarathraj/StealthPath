# Supplemental manifest: execution hashes and unregistered inputs

**Date:** 2026-12-05.
**Status:** supplemental. It adds records and replaces nothing. `CODE_SHA256SUMS.txt`, `PREREG_SHA256.txt`, the six step manifests and the preregistration are unchanged. Where they disagree with this file, they are the registered record and this file explains the difference.

## 1. `tools/benchmark/summarize.py`: registered hash vs executed hash

| | sha256 |
|---|---|
| registered (`CODE_SHA256SUMS.txt`, `code_sha256` in all six step manifests) | `6e43f8a9e20566c4aeb803eb157a0805d7a6b8406f0c3208579d5e37372da6e0` |
| executed (the file committed, which produced `summary.json` and `comparison_tables.md`) | `b983e5aa8d64d7783082c48767434821cd7c34508f93ea79f898b0dfe2cd3dcb` |

**The whole difference** is two arguments on lines 197–198:

```diff
-    (run / "summary.json").write_text(json.dumps(out, indent=1, default=str))
-    (run / "comparison_tables.md").write_text(_tables(out))
+    (run / "summary.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
+    (run / "comparison_tables.md").write_text(_tables(out), encoding="utf-8")
```

**Why.** On 2026-12-05 at 19:16 IST, the first `summarize` crashed while writing `comparison_tables.md`: Windows' default cp1252 codec cannot encode `≥` (U+2265). `run1/logs/OPERATOR_NOTES.txt` records this.

**Evidence that nothing computational changed:**
- Removing exactly those two `, encoding="utf-8"` arguments from the committed file reproduces the registered digest `6e43f8a9…` byte-for-byte. This was checked 2026-12-05.
- The first attempt had already written `summary.json` before it crashed. That file is kept as `run1/logs/summary.first_attempt.json` and is byte-identical to the final `run1/summary.json` (`0feb6b10…`).
- A rerun of the fixed `summarize` on a copy of `run1` reproduced both outputs byte-for-byte. This was done in clean clones in both line-ending modes.

`summarize.py` only aggregates the step outputs. No step manifest's results depend on it.

## 2. Inputs read at runtime but recorded in no registered manifest

| path | sha256 | note |
|---|---|---|
| `docs/conference_2026/robustness_execution/partitions_v1.json` | `4c377aed65eee0e8e81490403896b34bd309c26c4282e47b0f8e7599b49817ed` | Parsed at runtime for partition P0, which every case uses. It is not in `tools/robustness/frame.py` `FROZEN` and not in any step manifest's `frozen_inputs`. This is its first recorded digest. The file is committed unchanged; the preregistration and `FROZEN` are not edited |

## 3. Code written after the registered run

| path | sha256 | note |
|---|---|---|
| `tools/benchmark/posthoc_route_reuse.py` | `574450dfa5727066231d48ef9a4a339619f0f214b8f75d3049fb7399ccb33113` | The post-hoc control (report §6). It is not preregistered, so `CODE_SHA256SUMS.txt` does not list it. Output: `run1/posthoc/route_reuse.json` (`07f58234…`) |

## 4. Checkable form

Run this from the repository root. It needs a checkout where `.gitattributes` stores these paths with `-text`, so their bytes are not rewritten:

    grep -E '^[0-9a-f]{64} \*' docs/conference_2026/option2_benchmark/SUPPLEMENTAL_MANIFEST.md | sha256sum -c

These are the lines it checks:

```
b983e5aa8d64d7783082c48767434821cd7c34508f93ea79f898b0dfe2cd3dcb *tools/benchmark/summarize.py
4c377aed65eee0e8e81490403896b34bd309c26c4282e47b0f8e7599b49817ed *docs/conference_2026/robustness_execution/partitions_v1.json
574450dfa5727066231d48ef9a4a339619f0f214b8f75d3049fb7399ccb33113 *tools/benchmark/posthoc_route_reuse.py
```
