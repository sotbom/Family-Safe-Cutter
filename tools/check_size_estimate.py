"""
Compare the EXPECTED SIZE estimate with real exports (Backlog B-37).

Standard library only. The app does not run this file. Run it by hand:

    python tools/check_size_estimate.py VIDEO [--pieces 3] [--seconds 20]

It takes some short pieces from the video (spread over its length),
encodes them with the same video settings as the export
(libx264, preset medium, CRF of each quality preset), and compares
the real video bitrate with the estimate of estimate_output_bytes.
Audio is not encoded: the export uses AAC 320 kbit/s per stream,
and the estimate adds exactly that.

The source video is only read. The pieces go to a temporary folder,
which the tool deletes at the end.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

sys.path.insert(0, REPO)

import FamilySafeCutter as app  # noqa: E402

Cutter = app.FamilySafeCutter


def tool(name):

    path = os.path.join(REPO, "assets", name + ".exe")

    if not os.path.isfile(path):
        sys.exit(f"{path} was not found.")

    return path


def probe(video):

    result = subprocess.run(
        [
            tool("ffprobe"), "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", video
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True
    )

    return json.loads(result.stdout)


def encode_piece(video, start, seconds, crf, out_path):

    """Video only, same codec settings as export_video."""

    subprocess.run(
        [
            tool("ffmpeg"), "-v", "error", "-y",
            "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}",
            "-i", video,
            "-map", "0:v:0", "-an", "-sn", "-dn",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            out_path
        ],
        check=True
    )

    return os.path.getsize(out_path)


def main():

    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("video")
    parser.add_argument("--pieces", type=int, default=3)
    parser.add_argument("--seconds", type=float, default=20.0)
    args = parser.parse_args()

    info = probe(args.video)
    video = Cutter.video_stream_info(info)
    duration = float(info.get("format", {}).get("duration", 0))

    if duration <= 0:
        sys.exit("The video has no duration.")

    seconds = min(args.seconds, duration / args.pieces)
    starts = [
        duration * (index + 1) / (args.pieces + 1) - seconds / 2
        for index in range(args.pieces)
    ]

    width = video["width"] or 1920
    height = video["height"] or 1080
    fps = video["fps"] or 25.0
    pixels = width * height * fps

    print(f"Video:  {os.path.basename(args.video)}")
    print(
        f"Source: {int(width)}x{int(height)} at {fps:.3f} fps, "
        f"video {video['video_kbps'] or 0:.0f} kbit/s"
    )
    print(
        f"Pieces: {args.pieces} x {seconds:.0f} s "
        f"(at {', '.join(f'{s:.0f}' for s in starts)} s)"
    )
    print()
    print(
        f"{'Preset':<10}{'CRF':>4}{'Real kbit/s':>13}"
        f"{'Estimate':>10}{'Diff':>8}{'Real bpp':>10}"
    )

    with tempfile.TemporaryDirectory(prefix="fsc_size_") as folder:

        for name, crf in app.QUALITY_PRESETS.items():

            total = 0

            for index, start in enumerate(starts):

                total += encode_piece(
                    args.video,
                    start,
                    seconds,
                    crf,
                    os.path.join(folder, f"{name}_{index}.mkv")
                )

            real_kbps = total * 8 / 1000 / (seconds * len(starts))

            # Video part of the estimate (no audio, no container).
            estimate_kbps = Cutter.estimate_output_bytes(
                1000, crf, 0, width, height, fps, video["video_kbps"]
            ) * 8 / 1000 / 1000 / 1.01

            diff = (estimate_kbps - real_kbps) / real_kbps * 100
            bpp = real_kbps * 1000 / pixels

            print(
                f"{name:<10}{crf:>4}{real_kbps:>13.0f}"
                f"{estimate_kbps:>10.0f}{diff:>+7.0f}%{bpp:>10.4f}"
            )


if __name__ == "__main__":
    main()
