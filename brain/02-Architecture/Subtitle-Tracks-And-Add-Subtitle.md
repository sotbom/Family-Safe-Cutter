---
type: architecture
status: active
updated: 2026-12-07
tags: [architecture, subtitles, metadata]
---

# Subtitle Tracks and ADD SUBTITLE

Version 2.3 adds three things:
1. The export keeps the language, the name and the default mark of each subtitle track (B-06).
2. The export stores its cut list in the output (B-41).
3. ADD SUBTITLE puts a corrected `.srt` into a cut video. The app moves the subtitle times to match the cuts (B-41).

Retiming itself does not change. See [[Subtitle-Retiming]].

## 1. Track names and languages in the export
Before 2.3, all exported subtitle tracks had the language `und` and no name.
Cause: each retimed track comes from a temporary `.srt` input. These files have no tags. `-map_metadata 0` copies only the global tags.

Now `subtitle_metadata_args` adds these output options for each retimed track (N = 0, 1, 2 … in output order):
```
-metadata:s:s:N language=<source language or und>
-metadata:s:s:N title=<source title>            (only if the source has one)
-metadata:s:s:N handler_name=<source title>     (only MP4/MOV)
-disposition:s:N default | forced | 0           (from the source)
```
- MKV stores `title`. MP4/MOV store it as `name`, and players such as PotPlayer and VLC show `handler_name`.
- The export keeps all SubRip tracks (decision of the user). See [[ADR-015-Keep-Subtitle-Track-Names]].
- Measured on 2026-12-07 with a 60 s part of Arcane S01E01 (33 SubRip tracks): MKV and MP4 output show `eng` / `eng "SDH"` / `ara` / `cze` … and the first track as default.

## 2. Cut list in the export (cut record)
`start_export` makes a cut record (`build_cut_record`). Example:
```json
{"app":"Family-Safe-Cutter","format":1,"version":"2.3","source":"Film.mkv",
 "source_duration":2575.04,"cuts":[[10.0,20.0],[35.0,40.0]]}
```
- The export stores it as the global tag `FAMILY_SAFE_CUTS`. For MP4/MOV it also adds `-movflags +use_metadata_tags`. Without this flag the MP4 muxer drops unknown tags.
- After "EXPORT COMPLETE", the app writes the same text to `<output>.fscuts.json` (the sidecar), when the checkbox ALSO SAVE THE CUT LIST FILE is selected (default: selected, since 4.0, [[ADR-022-Optional-Cut-List-File-And-Temp-Preview]]). The value at export start is used (`export_save_cut_list`).
- `find_cut_record` reads the tag first, then the sidecar.
- The cuts are the merged cuts (`normalize_cuts`), in seconds of the source video.
See [[ADR-016-Store-Cut-List-In-Export]].

## 3. ADD SUBTITLE
The `+ ADD SUBTITLE` button is in the header. It opens a panel with these fields: CUT VIDEO, SRT FILE, LANGUAGE, TRACK NAME, MAKE THIS THE DEFAULT SUBTITLE TRACK, SAVE AS.

Sequence (`add_subtitle_worker`, worker thread, no Tk calls):
1. ffprobe reads the cut video. `find_cut_record` gets the cut list. If there is no cut list, the app shows a clear message and stops.
2. If the video length is not the kept length of the cut list (± 1 s), the result message has a warning.
3. `decode_srt_bytes` reads the `.srt`: UTF-8 with BOM, UTF-16 with BOM, UTF-8, then Windows-1252.
4. FFmpeg cleans the text (`-c:s srt`), as in the export. `retime_srt` expects clean text (B-23, B-24).
5. `cut_timeline(record).retime_srt(...)` moves the times. This is the protected export code, without a change.
6. FFmpeg copies all streams (`-map 0 -c copy`) and adds the new track (`srt` for MKV, `mov_text` for MP4/MOV) with the language and name. It keeps the global tags. The new file also gets a sidecar.
7. The app deletes the temporary folder `.family_safe_addsub_*`.

Rules:
- SAVE AS must be a new file with the same file type as the video. The app never changes the cut video itself.
- Default name: `<video>-sub.<ext>`.
- If the new track is the default track, the other tracks lose their default mark.
- Measured on 2026-12-07: the added track has the same times as the track that the export retimed.
- MP4/MOV: after the copy, the old tracks keep `handler_name` but lose `name`. Players show `handler_name`, so the names stay visible.
See [[ADR-017-Add-Subtitle-To-Cut-Video]].

## 4. Why can the subtitle text change between plays? (for the user)
- The subtitles in these files are fixed text tracks. The release group put them in the file (here: the Netflix text). The text is the same at each play.
- Family-Safe-Cutter and its player (mpv) do no speech recognition. They show only the text in the file.
- The file has many tracks, for example English and English SDH (SDH has extra text such as "[door opens]"). If the player selects a different track, you see different words. Before version 2.3, all exported tracks had the language `und` and no name. So a player could not tell them apart and could select a different track each time.
- Some players make their own subtitles from the sound (speech recognition, "AI subtitles"). PotPlayer has this function (real-time subtitles). Windows 11 Live Captions does this too. This text can change between plays, because it is a new guess each time. It is not the text in the file.
- What to do: in PotPlayer, open the subtitle menu and select the track by name (for example "English" or "SDH"). Make sure that the real-time (AI) subtitle function is off.
- Confirmed on 2026-12-07: PotPlayer showed its AI subtitles, also for the original video. All 33 tracks of the user's export were identical to the retimed original tracks (word for word). After the user selected the ENG track in PotPlayer, the subtitles were correct.

## 5. Limits
- A video that was exported before 2.3 has no cut list. ADD SUBTITLE cannot use it.
- If you cut an exported video again, its new cut list describes only the second cut (from the first export to the second). Use the `.srt` of the first export as the input in that case.
- Only SubRip (`.srt`) input.
