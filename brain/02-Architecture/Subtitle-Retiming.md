---
type: architecture
status: protected
updated: 2026-12-07
tags: [architecture, subtitles, protected]
---

# Subtitle Retiming

> [!danger] PROTECTED CODE
> Correct subtitle sync is a main reason for this app. Do not rewrite this code without tests.

## 1. Scope
- Only streams with `codec_name == "subrip"` are processed.
- The app skips other subtitle formats (ASS, PGS, VobSub, mov_text). It shows a status message.

## 2. Sequence (`prepare_subtitles`)
For each SubRip stream:
1. `extract_subtitle` runs `ffmpeg -i <source> -map 0:<index> -c:s srt subtitle_NNN_original.srt`.
2. `retime_srt` writes `subtitle_NNN_retimed.srt`.
3. If the retimed file has no timing line (no text in the kept parts), the app skips the track and sends a status note. FFmpeg cannot read an empty `.srt` (B-44, [[ADR-018-Skip-Empty-Subtitle-Tracks]]).
4. The retimed file becomes an extra FFmpeg input. See [[Export-Pipeline]].

## 3. Retime algorithm (`retime_srt`)
1. Read the file as UTF-8 (BOM allowed). Split blocks on blank lines.
2. For each kept segment (in order), for each block:
   1. Find the line with `-->`. Parse start and end.
   2. Calculate the overlap of the block with the kept segment.
   3. If there is no overlap, skip the block for this segment.
   4. New time = output offset + (overlap time − segment start).
3. After each segment, add the segment length to the output offset.
4. Write the blocks. Renumber them from 1.

Result:
- A subtitle fully inside a cut is removed.
- A subtitle partly inside a cut is clipped.
- A subtitle that crosses a cut appears as two blocks, one in each kept segment.

## 4. Example
Cut (20 s, 40 s). Subtitle 45 s → 47 s becomes 25 s → 27 s.

## 5. Possible improvements
See [[Backlog]]: B-07 (other formats), B-23 and B-24 (closed: not reachable).
B-06 (language and name of each track) is done in version 2.3. ADD SUBTITLE (B-41) also uses `retime_srt`, without a change. See [[Subtitle-Tracks-And-Add-Subtitle]].
That note also tells why subtitle text can seem to change between plays (another track, or the player's own AI subtitles).

> [!warning] `retime_srt` expects clean SRT text, as FFmpeg writes it in `extract_subtitle`. It fails on two blank lines between blocks and on position tags (B-23, B-24). Do not give it a raw SRT file from the user without a fix.

## 6. Tests
`tests/test_retime_srt.py` tests this algorithm, and the examples in section 4. Run `python -m unittest -v` before and after each change. See [[ADR-006-Standard-Library-Unittest]].
