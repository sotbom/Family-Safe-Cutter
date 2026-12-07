---
type: architecture
status: protected
updated: 2026-12-07
tags: [architecture, export, ffmpeg, protected]
---

# Export Pipeline

> [!danger] PROTECTED CODE
> Do not rewrite this pipeline unless the user asks for that exact change.
> Read [[ADR-001-Keep-V3-Export-Pipeline]] and [[Rules-and-Constraints]] first.

## 1. Sequence
1. The user clicks EXPORT. `start_export` runs on the main thread.
2. `start_export` checks: FFmpeg and FFprobe exist, input exists, one cut minimum,
   output is set, output is not the source, output folder exists, output duration > 0.1 s.
3. If the output file exists, the app asks before it replaces the file.
4. `start_export` starts `export_video` in a daemon thread.
5. `export_video` makes a temporary folder `.family_safe_v4_*` in the output folder.
6. `prepare_subtitles` writes one retimed SRT file per SubRip stream. See [[Subtitle-Retiming]].
7. `build_filter_complex` makes the filter graph.
8. `export_video` builds the FFmpeg command and starts FFmpeg.
9. The loop reads `out_time_ms=` lines from stdout and sends progress messages.
10. At the end, the app deletes the temporary folder.

## 2. Filter graph
For each kept segment *i*:
```
[0:v]trim=start=S:end=E,setpts=PTS-STARTPTS[v<i>]
[0:<audio index>]atrim=start=S:end=E,asetpts=PTS-STARTPTS[a<k>_<i>]
```
Then:
```
[v0][v1]...concat=n=N:v=1:a=0[vout]
[a<k>_0][a<k>_1]...concat=n=N:v=0:a=1[aout<k>]     (one per audio stream)
```
Only the first video stream (`[0:v]`) is used.

## 3. Command structure (order is important)
```
ffmpeg -hide_banner -y -progress pipe:1 -nostats
  -i <source>                     input 0
  -i <retimed_1.srt> ...          inputs 1..N
  -filter_complex <graph>
  -map [vout]
  -map [aout0] -map [aout1] ...
  -map 1:0 -map 2:0 ...           retimed subtitles
  -map 0:t?                       attachments (only if present and output is not MP4/MOV)
  -c:v libx264 -preset medium -crf <16|18|20>
  -c:a aac -b:a 320k              (only if audio)
  -c:s srt | mov_text             (only if subtitles; mov_text for MP4/MOV)
  -c:t copy                       (only if attachments are kept)
  -metadata:s:s:N language=… title=…  -disposition:s:N …   (each subtitle track, since 2.3)
  -map_metadata 0 -map_chapters -1
  -metadata FAMILY_SAFE_CUTS=<json>   (+ -movflags +use_metadata_tags for MP4/MOV, since 2.3)
  <output>
```
> [!note] Output container (B-02)
> `is_mp4_family_output` is true for `.mp4`, `.mov` and `.m4v`. These containers cannot store SubRip or attachments.
> For them, the export uses `-c:s mov_text` and does not map attachments. It sends the status `FONTS SKIPPED`.
> MKV output does not change. Other types (`.webm`, `.avi`) use the MKV rules. See [[Backlog]] item B-25.
> [!note] Track metadata and cut list (version 2.3)
> The user approved these two additions to the protected command. See [[ADR-015-Keep-Subtitle-Track-Names]], [[ADR-016-Store-Cut-List-In-Export]] and [[Subtitle-Tracks-And-Add-Subtitle]].
> After "EXPORT COMPLETE", the app also writes `<output>.fscuts.json`.
> [!warning] All `-i` inputs must come before `-filter_complex` and `-map`.
> A wrong order gives the error "Option map ... cannot be applied to input url".

## 4. Progress and ETA
- percent = `out_time_ms` / 1,000,000 / output duration × 100.
- `estimate_remaining`: total = elapsed / fraction; remaining = total − elapsed.
- The UI shows `EXPORTING // 42.7% // ETA 3m 18s` and `ELAPSED .. // REMAINING ..`.

## 5. Errors and cancel
- `read_stderr` keeps the last 12 lines of FFmpeg stderr.
- If FFmpeg fails or the user cancels, the app deletes the output file.
- Cancel: `cancel_export` sets `cancel_requested`. The loop calls `terminate_process`.
- `terminate_process` calls `kill()` (on Windows: `TerminateProcess`). Then it waits up to 5 s for the exit.
  The wait is necessary: Windows does not let the app delete the output file while FFmpeg has it open.
- Do not use `CTRL_BREAK_EVENT`. It does not reach FFmpeg, because the app does not start FFmpeg with `CREATE_NEW_PROCESS_GROUP`.
  Before the fix (B-03), FFmpeg continued after "Export cancelled." when the app ran with a console.
- Closing the window during an export (`close()` in `main()`) also calls `terminate_process`.

## 6. Quality
| UI value | CRF |
|---|---|
| Very High (default) | 16 |
| High | 18 |
| Balanced | 20 |
