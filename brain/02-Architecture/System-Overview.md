---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, overview]
---

# System Overview

## 1. Data flow
```mermaid
flowchart TD
    U[User] -->|choose_input| P[probe_media<br/>worker thread]
    P -->|ffprobe JSON| S[(streams:<br/>audio, subtitle, attachment)]
    P -->|media_loaded| Q[[ui_queue]]
    U -->|mouse / arrow keys| T[Timeline<br/>START / END handles]
    T -->|request_preview 300 ms| PV[generate_preview<br/>ffmpeg -frames:v 1]
    PV -->|preview| Q
    U -->|ADD CUT| C[self.cuts<br/>normalize_cuts]
    U -->|EXPORT| SE[start_export<br/>checks]
    SE --> EX[export_video<br/>worker thread]
    C --> K[calculate_kept_segments]
    K --> FC[build_filter_complex]
    K --> SUB[prepare_subtitles<br/>extract + retime_srt]
    FC --> CMD[FFmpeg command]
    SUB --> CMD
    CMD -->|-progress pipe:1| EX
    EX -->|progress / success / error / finished| Q
    Q -->|every 100 ms| G[poll_ui_queue<br/>main thread updates widgets]
```

## 2. Components
| Component | Note |
|---|---|
| FFmpeg discovery | [[FFmpeg-Discovery-and-Packaging]] |
| Timeline and cuts | [[Timeline-and-Cuts]] |
| Preview | [[Preview-System]] |
| Export | [[Export-Pipeline]] |
| Subtitles | [[Subtitle-Retiming]] |
| Threads | [[Threading-and-UI-Queue]] |
| Look and feel | [[UI-Theme]] |

## 3. Structure of the code
All code is in one class, `FamilySafeCutter`, in `FamilySafeCutter.py`.
The function `main()` makes the Tk root window and the class instance.
It also sets the close handler. The close handler stops a running export.
For each method, see [[Code-Map]].
