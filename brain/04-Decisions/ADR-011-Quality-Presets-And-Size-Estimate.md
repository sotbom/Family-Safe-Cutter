---
type: decision
id: ADR-011
status: accepted
updated: 2026-12-07
tags: [adr, export, quality]
---

# ADR-011 — Quality presets High / Balanced / Low and expected size

## Context
The old quality list had "Very High", "High" and "Balanced" (CRF 16, 18, 20). The names did not tell the user the result, and the user did not know the size of the output file. The export engine is protected ([[ADR-001-Keep-V3-Export-Pipeline]]). Only the CRF value that `export_video` gets from `get_crf` can change.

## Decision
- Presets in `QUALITY_PRESETS`: High = CRF 18, Balanced = CRF 23, Low = CRF 28. Default: Balanced. The libx264 preset stays `medium`.
- The OUTPUT panel shows `EXPECTED SIZE // ~N MB (ESTIMATE)`. It updates when the preset, the cuts or the input change.
- `estimate_output_bytes` (pure) calculates the size: kept duration × (video kbit/s + 320 kbit/s for each audio stream) × 1.01.
- Video kbit/s = width × height × fps × bits per pixel for the CRF (0.10 / 0.06 / 0.035). It is not more than a part of the source video bitrate (1.0 / 0.7 / 0.45).
- `video_stream_info` reads width, height, fps and bitrate from the ffprobe JSON. Without a value, the estimate uses 1920 × 1080 at 25 fps.

Decided by the user on 2026-12-07 (values and default).

## Consequences
- The user sees the effect of a preset before the export.
- The value is only an estimate. The real size depends on the picture (dark, calm films are smaller, grain and action are bigger).
- Balanced (CRF 23) gives smaller files than the old default (CRF 16), with a little less detail.
