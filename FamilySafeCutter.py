import os
import json
import shutil
import sys
import subprocess
import threading
import queue
import tempfile
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


# The one place for the version number. The window title and the
# header label both use it.
APP_VERSION = "4.0"
APP_TITLE = f"FAMILY-SAFE CUTTER - V{APP_VERSION}"

SUPPORTED_VIDEO_TYPES = (
    "*.mkv *.mp4 *.mov *.m4v *.webm *.avi *.ts"
)

# PLAYER (B-27): a double-click on a cut moves the player to
# this many seconds before the cut.
JUMP_BEFORE_CUT = 3.0

# PLAYER (B-27): how often the player thread asks mpv for the
# playback position, in seconds.
PLAYER_POLL_INTERVAL = 0.04

# EXPORT button: one button for export and cancel.
# Gray (disabled) without media, green when media is loaded,
# red CANCEL while the export runs.
EXPORT_BUTTON_TEXT = ">> EXPORT FAMILY-SAFE VIDEO"
CANCEL_BUTTON_TEXT = "[X] CANCEL EXPORT"
CANCELLING_BUTTON_TEXT = "STOPPING EXPORT..."

# EXPORT: encoding quality presets -> libx264 CRF value.
# Lower CRF = better picture and a bigger file.
QUALITY_PRESETS = {
    "High": 18,
    "Balanced": 23,
    "Low": 28
}

DEFAULT_QUALITY = "Balanced"

# EXPECTED SIZE: estimated video bits per pixel for each CRF
# (libx264, preset medium), and the largest part of the
# source video bitrate that the new video can use.
# A new encode of an already compressed source is bigger at
# CRF 18 than the source. Measured with
# tools/check_size_estimate.py on 720p web video (B-37):
# CRF 18 = 1.56-1.66 x, CRF 23 = 0.93-1.0 x,
# CRF 28 = 0.56-0.61 x the source video bitrate.
SIZE_BITS_PER_PIXEL = {
    18: 0.10,
    23: 0.06,
    28: 0.035
}

SIZE_SOURCE_CAP = {
    18: 1.6,
    23: 0.95,
    28: 0.58
}

# The export encodes each audio stream as AAC 320 kbit/s.
EXPORT_AUDIO_KBPS = 320

# Cut record (B-41): the export stores its cut list in the
# output file (global tag) and in a sidecar JSON file.
CUT_RECORD_TAG = "FAMILY_SAFE_CUTS"
CUT_RECORD_FORMAT = 1
CUT_RECORD_SIDECAR_SUFFIX = ".fscuts.json"

# Help text of the (i) mark next to the cut list checkbox.
CUT_LIST_HELP = (
    "Saves a small text file next to the new video: "
    "<video>.fscuts.json. It lists the parts that you cut out.\n\n"
    "+ ADD SUBTITLE uses this list to fit a subtitle that was "
    "made for the original video into the cut video.\n\n"
    "The cut list is also stored inside the video file, so the "
    "file is optional. Keep it if another program can change "
    "the video later (for example a converter), because that "
    "can remove the list inside the video."
)

# ADD SUBTITLE (B-41): language codes (ISO 639-2) in the list.
# The user can also type another 3-letter code.
SUBTITLE_LANGUAGES = (
    "eng", "ger", "fre", "spa", "ita", "dut", "por", "pol",
    "cze", "slo", "hun", "rum", "dan", "swe", "nor", "fin",
    "gre", "tur", "rus", "ukr", "ara", "heb", "hin", "jpn",
    "kor", "chi", "und",
)

# More difference than this between the stored cut list and
# the real length of the video gives a warning.
ADD_SUBTITLE_LENGTH_TOLERANCE = 1.0


# ============================================================
# COLORS
# ============================================================

BG = "#080C0A"
PANEL = "#0D1410"
PANEL_2 = "#101A14"
BORDER = "#1E3928"

GREEN = "#39FF88"
GREEN_DIM = "#208A4A"
GREEN_DARK = "#123D25"

TEXT = "#D9FFE5"
TEXT_DIM = "#71977E"

RED = "#FF5264"
RED_DARK = "#4D1820"

PLAYHEAD = "#FFC04D"

# Yellow line of a waiting C mark on the cut timeline.
CUT_MARK = "#FFF04D"

WHITE = "#FFFFFF"
BLACK = "#000000"


class FamilySafeCutter:

    # ========================================================
    # INIT
    # ========================================================

    def __init__(self, root):

        self.root = root
        self.root.title(APP_TITLE)
        self.root.iconbitmap(self.get_icon_path())

        # B-27: the player is larger, but the window must fit
        # the screen (for example 1536 x 960 at 125 % scaling).
        window_height, self.preview_height = (
            self.window_layout(
                self.root.winfo_screenheight()
            )
        )

        self.root.geometry(
            f"1180x{window_height}"
        )
        self.root.minsize(900, 680)

        self.input_file = ""
        self.output_file = ""

        self.duration = 0.0

        self.cuts = []

        # Index of the cut selected in the 03 // CUTS list.
        self.selected_cut = None

        self.media_info = {}

        self.audio_streams = []
        self.subtitle_streams = []
        self.attachment_streams = []

        self.process = None
        self.worker = None

        self.cancel_requested = False

        self.ui_queue = queue.Queue()

        self.preview_job = None
        self.preview_process = None
        self.preview_image = None

        self.start_time = 0.0
        self.end_time = 0.0

        self.active_handle = "start"

        self.dragging = False

        self.timeline_height = 90

        self.ffmpeg_override = None

        # ----------------------------------------------------
        # EXPORT STATE
        # ----------------------------------------------------

        self.export_started_at = None
        self.export_output_duration = 0.0

        self.export_temp_dir = None

        self.last_ffmpeg_error = ""

        # Cut record (JSON text) of the running export (B-41).
        self.export_cut_json = ""

        # ADD SUBTITLE panel and its worker (B-41).
        self.add_sub_window = None
        self.add_sub_worker = None

        # Path of the last file that was exported without error.
        # The OPEN IN FOLDER button of the "done" window uses it.
        self.last_output_file = ""

        # ----------------------------------------------------
        # PLAYER STATE (B-27)
        # ----------------------------------------------------

        # mpv.exe process and the thread that talks to it.
        self.player_process = None
        self.player_thread = None

        # Main thread -> player thread commands.
        self.player_commands = queue.Queue()
        self.player_stop = threading.Event()

        # True when the IPC connection to mpv works.
        self.player_ready = False

        # Last position (seconds) and pause state from mpv.
        self.player_position = None
        self.player_paused = True

        # Frames per second from mpv, and the last D/F target
        # (quick presses add up from it).
        self.player_fps = None
        self.step_target = None
        self.step_time = 0.0

        # Player position before an export unloads the video
        # (to free memory). None = nothing to reload.
        self.player_resume_position = None

        # First C press: the cut mark, until the second C.
        self.pending_cut_mark = None

        # Cut lists before each added cut, for ESC (undo).
        self.cut_undo = []

        # Cut number that the red overlay shows now.
        self.overlay_cut = None
        self.overlay_dirty = True

        self.build_ui()
        self.install_player_keys()
        self.check_ffmpeg()

        # Start mpv after the window is on the screen
        # (mpv needs the window id of the video frame).
        self.root.after(
            300,
            self.start_player
        )

        self.root.after(
            30,
            self.poll_ui_queue
        )

    # ========================================================
    # WINDOWS / SUBPROCESS HELPERS
    # ========================================================

    @staticmethod
    def get_icon_path():

        if getattr(sys, "frozen", False):

            bundle_dir = getattr(
                sys,
                "_MEIPASS",
                os.path.dirname(sys.executable)
            )

        else:

            bundle_dir = os.path.dirname(
                os.path.abspath(__file__)
            )

        return os.path.join(
            bundle_dir,
            "icon.ico"
        )

    @staticmethod
    def window_layout(screen_height):

        """
        Return (window height, player height) for a screen
        height in pixels. Tall screens get a 480 px player.
        Smaller screens get a 400 px player and a window that
        leaves space for the taskbar. The timeline must be
        visible below the player.
        """

        window_height = max(
            680,
            min(980, screen_height - 70)
        )

        preview_height = (
            480
            if screen_height >= 1050
            else 400
        )

        return (
            window_height,
            preview_height
        )

    @staticmethod
    def hidden_startupinfo():

        """
        Prevent Windows console windows from flashing whenever
        FFmpeg / FFprobe is launched.

        This is important for both preview seeking and export.
        """

        if os.name != "nt":
            return None

        startupinfo = subprocess.STARTUPINFO()

        startupinfo.dwFlags |= (
            subprocess.STARTF_USESHOWWINDOW
        )

        startupinfo.wShowWindow = (
            subprocess.SW_HIDE
        )

        return startupinfo

    def subprocess_kwargs(self):

        kwargs = {}

        startupinfo = (
            self.hidden_startupinfo()
        )

        if startupinfo is not None:

            kwargs["startupinfo"] = startupinfo
            kwargs["creationflags"] = (
                subprocess.CREATE_NO_WINDOW
            )

        return kwargs

    @staticmethod
    def explorer_select_command(path):

        """
        Return the command that opens Windows Explorer with
        the file selected (B-11).

        Explorer needs backslashes and this exact form:
            explorer /select,"C:\\folder\\file.mkv"
        It is a string, not a list, because subprocess would
        put the quotes around the whole "/select,..." text,
        and Explorer does not understand that.
        """

        return (
            'explorer /select,"'
            + os.path.normpath(
                os.path.abspath(path)
            )
            + '"'
        )

    def open_output_folder(self):

        path = self.last_output_file

        if not path:
            return

        folder = os.path.dirname(
            os.path.abspath(path)
        )

        try:

            if os.path.isfile(path):

                # Explorer is a normal window program.
                # Do not hide it with subprocess_kwargs.
                subprocess.Popen(
                    self.explorer_select_command(
                        path
                    )
                )

            elif os.path.isdir(folder):

                os.startfile(folder)

            else:

                messagebox.showerror(
                    "NOT FOUND",
                    "The output file and its folder "
                    "do not exist anymore."
                )

        except Exception as exc:

            messagebox.showerror(
                "OPEN FOLDER",
                f"Cannot open the folder:\n\n{exc}"
            )

    def add_tooltip(self, widget, text):

        """Show a small dark help box while the mouse is on widget."""

        tip = {"window": None}

        def show(event=None):

            if tip["window"] is not None:
                return

            window = tk.Toplevel(widget)
            window.overrideredirect(True)
            window.attributes("-topmost", True)

            tk.Label(
                window,
                text=text,
                bg=PANEL,
                fg=TEXT,
                font=("Cascadia Mono", 9),
                justify="left",
                wraplength=440,
                padx=10,
                pady=8,
                highlightthickness=1,
                highlightbackground=GREEN
            ).pack()

            window.geometry(
                f"+{widget.winfo_rootx() + 18}"
                f"+{widget.winfo_rooty() + 22}"
            )

            tip["window"] = window

        def hide(event=None):

            if tip["window"] is not None:
                tip["window"].destroy()
                tip["window"] = None

        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)
        widget.bind("<ButtonPress>", hide)

    # ========================================================
    # DONE WINDOW (EXPORT COMPLETE / SUBTITLE ADDED)
    # ========================================================

    def start_export_report(self, path, cut_list_note=""):

        """
        Collect the facts for the EXPORT COMPLETE window (UI
        thread), then read the new file with ffprobe in a worker
        thread. The worker sends "export_report".
        """

        quality = self.quality_var.get()

        summary = {
            "source_duration": self.duration,
            "planned_duration": self.export_output_duration,
            "cuts": len(self.normalize_cuts()),
            "quality": quality,
            "crf": QUALITY_PRESETS.get(
                quality,
                QUALITY_PRESETS[DEFAULT_QUALITY]
            ),
            "export_seconds": (
                time.monotonic() - self.export_started_at
                if self.export_started_at
                else None
            ),
            "cut_list": cut_list_note,
        }

        threading.Thread(
            target=self.export_report_worker,
            args=(path, summary),
            daemon=True
        ).start()

    def export_report_worker(self, path, summary):

        """Worker thread: ffprobe the new file. No Tk calls."""

        info = {}

        ffprobe = self.find_ffprobe()

        if ffprobe:

            try:

                result = subprocess.run(
                    [
                        ffprobe,
                        "-v",
                        "error",
                        "-print_format",
                        "json",
                        "-show_format",
                        "-show_streams",
                        path
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=30,
                    **self.subprocess_kwargs()
                )

                if result.returncode == 0:
                    info = json.loads(result.stdout)

            except Exception:

                info = {}

        try:
            size = os.path.getsize(path)
        except OSError:
            size = None

        self.ui_queue.put(
            (
                "export_report",
                {
                    "path": path,
                    "rows": self.build_export_report(
                        path,
                        info,
                        size,
                        summary
                    )
                }
            )
        )

    @staticmethod
    def format_clock(seconds):

        """Length as "1:02:03" or "38:10" (whole seconds)."""

        seconds = max(0, int(round(seconds or 0)))

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours:
            return f"{hours}:{minutes:02d}:{secs:02d}"

        return f"{minutes}:{secs:02d}"

    @staticmethod
    def format_exact_size(size_bytes):

        """File size as "312.4 MB" or "1.82 GB" (not an estimate)."""

        if size_bytes is None:
            return "unknown"

        megabytes = size_bytes / (1024 * 1024)

        if megabytes >= 1024:
            return f"{megabytes / 1024:.2f} GB"

        return f"{megabytes:.1f} MB"

    @classmethod
    def build_export_report(cls, path, info, size_bytes, summary):

        """
        Rows (label, text) for the EXPORT COMPLETE window.

        info    : ffprobe JSON of the new file ({} if not read)
        summary : facts from the export (source duration, cuts,
                  quality, export time)
        """

        info = info or {}

        streams = info.get("streams", [])

        try:
            new_duration = float(
                info.get("format", {}).get("duration")
            )
        except (TypeError, ValueError):
            new_duration = summary.get("planned_duration") or 0.0

        source_duration = summary.get("source_duration") or 0.0

        # From the rounded lengths, so the three numbers agree
        # (12.0 s -> 8.5 s shows "0:12 -> 0:09", "0:03 removed").
        removed = max(
            0,
            int(round(source_duration)) - int(round(new_duration))
        )

        cuts = summary.get("cuts") or 0

        rows = [
            ("FILE", os.path.basename(path)),
            ("FOLDER", os.path.dirname(os.path.abspath(path))),
            ("SIZE", cls.format_exact_size(size_bytes)),
            (
                "LENGTH",
                f"{cls.format_clock(source_duration)} -> "
                f"{cls.format_clock(new_duration)}"
            ),
            (
                "REMOVED",
                f"{cls.format_clock(removed)} in {cuts} "
                + ("cut" if cuts == 1 else "cuts")
            ),
        ]

        def kind(codec_type):
            return [
                s for s in streams
                if s.get("codec_type") == codec_type
                and not s.get("disposition", {}).get("attached_pic")
            ]

        video = kind("video")

        if video:

            first = video[0]

            text = (
                f"{first.get('width', '?')}x"
                f"{first.get('height', '?')}, "
                f"{str(first.get('codec_name', '?')).upper()}"
            )

            fps = cls.video_stream_info(info).get("fps")

            if fps:
                text += f", {fps:.3f}".rstrip("0").rstrip(".") + " fps"

            rows.append(("VIDEO", text))

        def tracks(items):

            if not items:
                return "none"

            languages = ", ".join(
                cls.stream_tag(s, "language") or "und"
                for s in items
            )

            codecs = ", ".join(sorted({
                str(s.get("codec_name", "?")).upper()
                for s in items
            }))

            word = "track" if len(items) == 1 else "tracks"

            return f"{len(items)} {word} ({languages}) {codecs}"

        if streams:

            rows.append(("AUDIO", tracks(kind("audio"))))
            rows.append(("SUBTITLES", tracks(kind("subtitle"))))

        rows.append(
            (
                "QUALITY",
                f"{summary.get('quality', '?')} "
                f"(CRF {summary.get('crf', '?')})"
            )
        )

        if summary.get("export_seconds") is not None:

            rows.append(
                (
                    "EXPORT TIME",
                    cls.format_duration_short(
                        summary["export_seconds"]
                    )
                )
            )

        if summary.get("cut_list"):

            rows.append(("CUT LIST FILE", summary["cut_list"]))

        return rows

    @staticmethod
    def cut_list_note(path, saved, error=""):

        """Text of the CUT LIST FILE row in the done window."""

        if not saved:
            return "not saved (the list is inside the video)"

        if error:
            return f"NOT SAVED: {error}"

        return "saved: " + os.path.basename(path) + CUT_RECORD_SIDECAR_SUFFIX

    def show_done_window(self, title, heading, rows, path, parent=None):

        """
        Dark window after an export or ADD SUBTITLE: the facts of
        the new file and OPEN IN FOLDER (Explorer with the file
        selected) and CLOSE.
        """

        owner = parent or self.root

        window = tk.Toplevel(owner)
        window.title(title)
        window.configure(background=BG)
        window.transient(owner)
        window.resizable(False, False)

        body = tk.Frame(
            window,
            background=BG,
            padx=22,
            pady=18
        )

        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=f"[ {heading} ]",
            background=BG,
            foreground=GREEN,
            font=("Cascadia Mono", 12, "bold")
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        for number, (label, text) in enumerate(rows, 1):

            tk.Label(
                body,
                text=label,
                background=BG,
                foreground=(RED if label == "WARNING" else TEXT_DIM),
                font=("Cascadia Mono", 9)
            ).grid(row=number, column=0, sticky="nw", padx=(0, 16), pady=2)

            tk.Label(
                body,
                text=text,
                background=BG,
                foreground=TEXT,
                font=("Cascadia Mono", 9),
                justify="left",
                anchor="w",
                wraplength=560
            ).grid(row=number, column=1, sticky="w", pady=2)

        buttons = tk.Frame(body, background=BG)

        buttons.grid(
            row=len(rows) + 1,
            column=0,
            columnspan=2,
            sticky="e",
            pady=(16, 0)
        )

        def open_in_folder(event=None):

            self.last_output_file = path
            window.destroy()
            self.open_output_folder()

        def close(event=None):

            window.destroy()

        ttk.Button(
            buttons,
            text="CLOSE",
            command=close
        ).pack(side="right", padx=(8, 0))

        open_button = ttk.Button(
            buttons,
            text="OPEN IN FOLDER",
            command=open_in_folder,
            style="Export.TButton"
        )

        open_button.pack(side="right")

        window.bind("<Escape>", close)
        window.bind("<Return>", open_in_folder)

        # Center the window over its owner.
        window.update_idletasks()

        x = owner.winfo_rootx() + max(
            0, (owner.winfo_width() - window.winfo_width()) // 2
        )

        y = owner.winfo_rooty() + max(
            0, (owner.winfo_height() - window.winfo_height()) // 3
        )

        window.geometry(f"+{x}+{y}")

        open_button.focus_set()

        try:
            window.grab_set()
        except tk.TclError:
            pass

    # ========================================================
    # FFMPEG
    # ========================================================

    def get_assets_dir(self):
        """
        Returns the assets directory.

        Normal Python execution:

            FamilySafeCutter/
            ├── FamilySafeCutter.py
            └── assets/
                ├── ffmpeg.exe
                └── ffprobe.exe

        PyInstaller --onedir:

            FamilySafeCutter/
            ├── FamilySafeCutter.exe
            └── _internal/
                └── assets/
                    ├── ffmpeg.exe
                    └── ffprobe.exe

        PyInstaller --onefile:

            PyInstaller extracts bundled files into
            sys._MEIPASS at runtime.
        """

        # --------------------------------------------
        # PyInstaller
        # --------------------------------------------

        if getattr(sys, "frozen", False):

            bundle_dir = getattr(
                sys,
                "_MEIPASS",
                os.path.dirname(
                    sys.executable
                )
            )

            return os.path.join(
                bundle_dir,
                "assets"
            )

        # --------------------------------------------
        # Normal Python execution
        # --------------------------------------------

        return os.path.join(
            os.path.dirname(
                os.path.abspath(__file__)
            ),
            "assets"
        )

    def find_executable(self, name):

        """
        Find FFmpeg/FFprobe ONLY from the application's
        bundled assets directory.

        The user does not need FFmpeg installed.
        """

        exe_name = (
            name
            if name.lower().endswith(".exe")
            else name + ".exe"
        )

        assets_dir = self.get_assets_dir()

        executable = os.path.join(
            assets_dir,
            exe_name
        )

        if os.path.isfile(executable):

            return executable

        return None

    def find_ffmpeg(self):

        if self.ffmpeg_override:

            if os.path.isfile(
                self.ffmpeg_override
            ):

                return self.ffmpeg_override

        return self.find_executable(
            "ffmpeg"
        )

    def find_ffprobe(self):

        return self.find_executable(
            "ffprobe"
        )

    def check_ffmpeg(self):

        ffmpeg = self.find_ffmpeg()
        ffprobe = self.find_ffprobe()

        if ffmpeg:

            self.ffmpeg_status.set(
                "FFMPEG  ● ONLINE"
            )

        else:

            self.ffmpeg_status.set(
                "FFMPEG  ● MISSING"
            )

        if ffprobe:

            self.ffprobe_status.set(
                "FFPROBE  ● ONLINE"
            )

        else:

            self.ffprobe_status.set(
                "FFPROBE  ● MISSING"
            )

        if ffmpeg and ffprobe:

            self.status_var.set(
                "SYSTEM READY // WAITING FOR INPUT"
            )

        else:

            self.status_var.set(
                "FFMPEG ASSETS MISSING"
            )
        
    

    # ========================================================
    # STYLE
    # ========================================================

    def build_style(self):

        style = ttk.Style()

        try:

            style.theme_use("clam")

        except tk.TclError:

            pass

        style.configure(
            ".",
            background=BG,
            foreground=TEXT,
            font=("Cascadia Mono", 10),
        )

        style.configure(
            "TFrame",
            background=BG,
        )

        style.configure(
            "Panel.TFrame",
            background=PANEL,
        )

        style.configure(
            "TLabel",
            background=BG,
            foreground=TEXT,
        )

        style.configure(
            "Dim.TLabel",
            background=BG,
            foreground=TEXT_DIM,
        )

        style.configure(
            "Title.TLabel",
            background=BG,
            foreground=GREEN,
            font=("Cascadia Mono", 20, "bold"),
        )

        style.configure(
            "Subtitle.TLabel",
            background=BG,
            foreground=TEXT_DIM,
            font=("Cascadia Mono", 9),
        )

        style.configure(
            "Section.TLabelframe",
            background=PANEL,
            foreground=GREEN,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )

        style.configure(
            "Section.TLabelframe.Label",
            background=PANEL,
            foreground=GREEN,
            font=("Cascadia Mono", 10, "bold"),
        )

        style.configure(
            "TButton",
            background=PANEL_2,
            foreground=GREEN,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=(12, 7),
            font=("Cascadia Mono", 9, "bold"),
        )

        style.map(
            "TButton",
            background=[
                ("active", GREEN_DARK),
                ("pressed", GREEN_DARK),
            ],
            foreground=[
                ("active", WHITE),
                ("pressed", WHITE),
            ],
        )

        style.configure(
            "Export.TButton",
            background=GREEN_DARK,
            foreground=GREEN,
            padding=(18, 9),
            font=("Cascadia Mono", 10, "bold"),
        )

        style.map(
            "Export.TButton",
            background=[
                ("disabled", "#1A201C"),
                ("active", GREEN),
                ("pressed", GREEN),
            ],
            foreground=[
                ("disabled", TEXT_DIM),
                ("active", BLACK),
                ("pressed", BLACK),
            ],
        )

        # The export button while the export runs (CANCEL).
        style.configure(
            "Cancel.TButton",
            background=RED,
            foreground=WHITE,
            padding=(18, 9),
            font=("Cascadia Mono", 10, "bold"),
        )

        style.map(
            "Cancel.TButton",
            background=[
                ("disabled", RED_DARK),
                ("active", "#FF7A88"),
                ("pressed", "#FF7A88"),
            ],
            foreground=[
                ("disabled", RED),
                ("active", BLACK),
                ("pressed", BLACK),
            ],
        )

        style.configure(
            "Danger.TButton",
            background=RED_DARK,
            foreground=RED,
        )

        style.configure(
            "TEntry",
            fieldbackground="#09110C",
            foreground=TEXT,
            insertcolor=GREEN,
            bordercolor=BORDER,
        )

        style.configure(
            "TCombobox",
            fieldbackground="#09110C",
            background=PANEL,
            foreground=TEXT,
            arrowcolor=GREEN,
            bordercolor=BORDER,
            lightcolor=PANEL,
            darkcolor=PANEL,
        )

        # A "readonly" combobox has its own colors in the clam
        # theme (white field, blue selected text). Keep it dark.
        style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", "#09110C"),
                ("disabled", PANEL)
            ],
            foreground=[
                ("disabled", TEXT_DIM),
                ("readonly", TEXT)
            ],
            selectbackground=[
                ("readonly", "#09110C")
            ],
            selectforeground=[
                ("readonly", TEXT)
            ],
            background=[
                ("active", GREEN_DARK),
                ("pressed", GREEN_DARK),
                ("readonly", PANEL)
            ],
            arrowcolor=[
                ("disabled", TEXT_DIM),
                ("active", GREEN)
            ],
            bordercolor=[
                ("focus", GREEN_DIM)
            ]
        )

        # The open list of a combobox is a Tk Listbox. Its
        # colors come from the option database.
        self.root.option_add(
            "*TCombobox*Listbox.background",
            "#09110C"
        )

        self.root.option_add(
            "*TCombobox*Listbox.foreground",
            TEXT
        )

        self.root.option_add(
            "*TCombobox*Listbox.selectBackground",
            GREEN_DARK
        )

        self.root.option_add(
            "*TCombobox*Listbox.selectForeground",
            GREEN
        )

        self.root.option_add(
            "*TCombobox*Listbox.font",
            ("Cascadia Mono", 10)
        )

        style.configure(
            "TCheckbutton",
            background=BG,
            foreground=TEXT,
            indicatorbackground="#09110C",
            indicatorforeground=GREEN,
        )

        style.map(
            "TCheckbutton",
            background=[
                ("active", BG)
            ],
            foreground=[
                ("active", GREEN)
            ]
        )

        style.configure(
            "Horizontal.TProgressbar",
            background=GREEN,
            troughcolor="#142018",
            bordercolor=BORDER,
            lightcolor=GREEN,
            darkcolor=GREEN,
        )

    # ========================================================
    # GUI
    # ========================================================

    def build_ui(self):

        self.build_style()

        self.status_var = tk.StringVar(
            value="SYSTEM INITIALIZING..."
        )

        self.ffmpeg_status = tk.StringVar(
            value="FFMPEG  ● CHECKING"
        )

        self.ffprobe_status = tk.StringVar(
            value="FFPROBE  ● CHECKING"
        )

        self.mpv_status = tk.StringVar(
            value="MPV  ● CHECKING"
        )

        self.player_time_var = tk.StringVar(
            value="PLAYHEAD // --:--:--.---"
        )

        self.duration_var = tk.StringVar(
            value="DURATION // --:--:--.---"
        )

        self.current_time_var = tk.StringVar(
            value="00:00:00.000"
        )

        self.start_var = tk.StringVar(
            value="00:00:00.000"
        )

        self.end_var = tk.StringVar(
            value="00:00:00.000"
        )

        # Output: folder and file name are separate fields.
        # start_export joins them (build_output_path).
        self.output_folder_var = tk.StringVar()
        self.output_name_var = tk.StringVar()

        self.quality_var = tk.StringVar(
            value=DEFAULT_QUALITY
        )

        # Also write "<output>.fscuts.json" after the export.
        self.save_cut_list_var = tk.BooleanVar(
            value=True
        )

        self.size_estimate_var = tk.StringVar(
            value="EXPECTED SIZE // --"
        )

        self.export_info_var = tk.StringVar(
            value="EXPORT IDLE"
        )

        # ----------------------------------------------------
        # ROOT
        # ----------------------------------------------------

        root_frame = ttk.Frame(
            self.root
        )

        root_frame.pack(
            fill="both",
            expand=True
        )

        # ----------------------------------------------------
        # HEADER
        # ----------------------------------------------------

        header = ttk.Frame(
            root_frame,
            padding=(18, 14, 18, 8)
        )

        header.pack(
            fill="x"
        )

        # Logo: the same mark as icon.ico (tools/make_icon.py).
        # A green timeline bar with a red cut in the middle.
        logo = tk.Canvas(
            header,
            width=46,
            height=26,
            background=BG,
            highlightthickness=0,
            borderwidth=0
        )

        logo.create_rectangle(
            2, 9, 15, 17,
            fill=GREEN,
            outline=""
        )

        logo.create_rectangle(
            19, 3, 28, 23,
            fill=RED,
            outline=""
        )

        logo.create_rectangle(
            32, 9, 45, 17,
            fill=GREEN,
            outline=""
        )

        logo.pack(
            side="left",
            padx=(0, 12)
        )

        ttk.Label(
            header,
            text="FAMILY-SAFE CUTTER",
            style="Title.TLabel"
        ).pack(
            side="left"
        )

        ttk.Label(
            header,
            text=f" // V{APP_VERSION}",
            style="Subtitle.TLabel"
        ).pack(
            side="left",
            padx=(5, 0),
            pady=(7, 0)
        )

        # Input media: path field and BROWSE in the header row.
        ttk.Button(
            header,
            text="BROWSE",
            command=self.choose_input
        ).pack(
            side="right",
            padx=(10, 0)
        )

        # Add a corrected .srt to a cut video (B-41).
        ttk.Button(
            header,
            text="+ ADD SUBTITLE",
            command=self.open_add_subtitle_panel
        ).pack(
            side="right",
            padx=(10, 0)
        )

        self.input_entry = ttk.Entry(
            header,
            state="readonly"
        )

        self.input_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(30, 0)
        )

        # ----------------------------------------------------
        # SCROLLABLE MAIN AREA
        # ----------------------------------------------------

        main_area = ttk.Frame(
            root_frame
        )

        main_area.pack(
            fill="both",
            expand=True
        )

        self.main_canvas = tk.Canvas(
            main_area,
            background=BG,
            highlightthickness=0,
            borderwidth=0,
        )

        self.main_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar = ttk.Scrollbar(
            main_area,
            orient="vertical",
            command=self.main_canvas.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.main_canvas.configure(
            yscrollcommand=scrollbar.set
        )

        content = ttk.Frame(
            self.main_canvas,
            padding=(18, 5, 18, 18)
        )

        self.main_window = (
            self.main_canvas.create_window(
                (0, 0),
                window=content,
                anchor="nw"
            )
        )

        def update_scroll(event=None):

            self.main_canvas.configure(
                scrollregion=self.main_canvas.bbox(
                    "all"
                )
            )

        content.bind(
            "<Configure>",
            update_scroll
        )

        def resize_content(event):

            self.main_canvas.itemconfigure(
                self.main_window,
                width=event.width
            )

        self.main_canvas.bind(
            "<Configure>",
            resize_content
        )

        self.main_canvas.bind_all(
            "<MouseWheel>",
            self.mousewheel
        )

        # ====================================================
        # PREVIEW
        # ====================================================

        preview_frame = ttk.LabelFrame(
            content,
            text="[ 01 // PLAYER ]",
            style="Section.TLabelframe",
            padding=12
        )

        preview_frame.pack(
            fill="x",
            pady=6
        )

        preview_holder = tk.Frame(
            preview_frame,
            bg="#050805",
            height=self.preview_height,
            highlightthickness=1,
            highlightbackground=BORDER
        )

        preview_holder.pack(
            fill="x"
        )

        preview_holder.pack_propagate(False)

        # mpv draws the video into this frame (B-27).
        self.video_frame = tk.Frame(
            preview_holder,
            bg=BLACK
        )

        self.video_frame.place(
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1
        )

        # A new player size needs a new red overlay size.
        self.video_frame.bind(
            "<Configure>",
            self.on_video_resize
        )

        # Text messages, and the PNG preview when mpv is
        # missing. It covers the video frame when visible.
        self.preview_label = tk.Label(
            preview_holder,
            text="NO MEDIA LOADED",
            bg="#050805",
            fg=TEXT_DIM,
            font=("Cascadia Mono", 11)
        )

        self.show_preview_message(
            "NO MEDIA LOADED"
        )

        preview_info = ttk.Frame(
            preview_frame
        )

        preview_info.pack(
            fill="x",
            pady=(8, 0)
        )

        ttk.Label(
            preview_info,
            textvariable=self.current_time_var,
            foreground=GREEN,
            font=("Cascadia Mono", 13, "bold")
        ).pack(
            side="left"
        )

        ttk.Label(
            preview_info,
            textvariable=self.duration_var,
            foreground=TEXT_DIM,
            font=("Cascadia Mono", 9)
        ).pack(
            side="right"
        )

        ttk.Label(
            preview_info,
            textvariable=self.player_time_var,
            foreground=PLAYHEAD,
            font=("Cascadia Mono", 10)
        ).pack(
            side="left",
            padx=(24, 0)
        )

        ttk.Label(
            preview_frame,
            text=(
                "SPACE PLAY/PAUSE  //  D / F  FRAME BACK / "
                "FORWARD  //  C  MARK, C AGAIN = CUT  //  "
                "X  CUT LEFT (TO MARK OR START)  //  "
                "V  CUT RIGHT (TO MARK OR END)  //  "
                "ESC  CANCEL MARK / UNDO CUT  //  S  SUBTITLES"
            ),
            foreground=TEXT_DIM,
            font=("Cascadia Mono", 8)
        ).pack(
            anchor="w",
            pady=(6, 0)
        )

        # ====================================================
        # TIMELINE
        # ====================================================

        timeline_frame = ttk.LabelFrame(
            content,
            text="[ 02 // CUT TIMELINE ]",
            style="Section.TLabelframe",
            padding=12
        )

        timeline_frame.pack(
            fill="x",
            pady=6
        )

        self.timeline = tk.Canvas(
            timeline_frame,
            height=90,
            background="#09110C",
            highlightthickness=1,
            highlightbackground=BORDER
        )

        self.timeline.pack(
            fill="x"
        )

        self.timeline.bind(
            "<Configure>",
            self.on_timeline_resize
        )

        self.timeline.bind(
            "<Button-1>",
            self.timeline_mouse_down
        )

        self.timeline.bind(
            "<B1-Motion>",
            self.timeline_mouse_drag
        )

        self.timeline.bind(
            "<ButtonRelease-1>",
            self.timeline_mouse_up
        )

        self.timeline.bind(
            "<Motion>",
            self.timeline_mouse_move
        )

        self.timeline.bind(
            "<Left>",
            lambda e: self.keyboard_move(-0.1)
        )

        self.timeline.bind(
            "<Right>",
            lambda e: self.keyboard_move(0.1)
        )

        self.timeline.bind(
            "<Shift-Left>",
            lambda e: self.keyboard_move(-1.0)
        )

        self.timeline.bind(
            "<Shift-Right>",
            lambda e: self.keyboard_move(1.0)
        )

        # ----------------------------------------------------
        # TIME CONTROLS
        # ----------------------------------------------------

        time_row = ttk.Frame(
            timeline_frame
        )

        time_row.pack(
            fill="x",
            pady=(10, 0)
        )

        ttk.Label(
            time_row,
            text="START"
        ).pack(
            side="left"
        )

        ttk.Label(
            time_row,
            textvariable=self.start_var,
            foreground=GREEN,
            font=("Cascadia Mono", 10, "bold")
        ).pack(
            side="left",
            padx=(7, 25)
        )

        ttk.Label(
            time_row,
            text="END"
        ).pack(
            side="left"
        )

        ttk.Label(
            time_row,
            textvariable=self.end_var,
            foreground=RED,
            font=("Cascadia Mono", 10, "bold")
        ).pack(
            side="left",
            padx=7
        )

        ttk.Button(
            time_row,
            text="+ ADD CUT",
            command=self.add_current_cut
        ).pack(
            side="right"
        )

        ttk.Label(
            timeline_frame,
            text=(
                "Drag handles  //  ← → = 0.1 sec  "
                "//  SHIFT + ← → = 1 sec"
            ),
            foreground=TEXT_DIM
        ).pack(
            anchor="w",
            pady=(8, 0)
        )

        # ====================================================
        # CUT LIST
        # ====================================================

        cuts_frame = ttk.LabelFrame(
            content,
            text="[ 03 // CUTS ]",
            style="Section.TLabelframe",
            padding=12
        )

        cuts_frame.pack(
            fill="x",
            pady=6
        )

        list_container = ttk.Frame(
            cuts_frame
        )

        list_container.pack(
            fill="x"
        )

        self.cut_list = tk.Listbox(
            list_container,
            height=6,
            bg="#080F0B",
            fg=GREEN,
            selectbackground=GREEN_DARK,
            selectforeground=WHITE,
            highlightthickness=1,
            highlightbackground=BORDER,
            relief="flat",
            font=("Cascadia Mono", 10),
            # Keep the selected cut when text is selected
            # in another field.
            exportselection=False
        )

        self.cut_list.pack(
            side="left",
            fill="both",
            expand=True
        )

        cut_scroll = ttk.Scrollbar(
            list_container,
            orient="vertical",
            command=self.cut_list.yview
        )

        cut_scroll.pack(
            side="right",
            fill="y"
        )

        self.cut_list.configure(
            yscrollcommand=cut_scroll.set
        )

        cut_buttons = ttk.Frame(
            cuts_frame
        )

        cut_buttons.pack(
            fill="x",
            pady=(8, 0)
        )

        ttk.Button(
            cut_buttons,
            text="REMOVE SELECTED",
            command=self.remove_selected_cut,
            style="Danger.TButton"
        ).pack(
            side="left"
        )

        ttk.Button(
            cut_buttons,
            text="CLEAR ALL",
            command=self.clear_cuts
        ).pack(
            side="left",
            padx=8
        )

        # A click on a cut: the cut is highlighted on the
        # timeline and the player moves to the cut start.
        self.cut_list.bind(
            "<<ListboxSelect>>",
            lambda event: self.on_cut_selected()
        )

        # B-27: double-click on a cut moves the player to
        # JUMP_BEFORE_CUT seconds before it.
        self.cut_list.bind(
            "<Double-Button-1>",
            lambda event: self.jump_to_selected_cut()
        )

        # ====================================================
        # STREAM INFO
        # ====================================================

        info_frame = ttk.LabelFrame(
            content,
            text="[ MEDIA STREAMS ]",
            style="Section.TLabelframe",
            padding=12
        )

        info_frame.pack(
            fill="x",
            pady=6
        )

        self.stream_info_var = tk.StringVar(
            value="NO MEDIA LOADED"
        )

        ttk.Label(
            info_frame,
            textvariable=self.stream_info_var,
            foreground=TEXT_DIM
        ).pack(
            anchor="w"
        )

        # ====================================================
        # OUTPUT
        # ====================================================

        output_frame = ttk.LabelFrame(
            content,
            text="[ 04 // OUTPUT ]",
            style="Section.TLabelframe",
            padding=12
        )

        output_frame.pack(
            fill="x",
            pady=6
        )

        folder_row = ttk.Frame(
            output_frame
        )

        folder_row.pack(
            fill="x"
        )

        ttk.Label(
            folder_row,
            text="FOLDER",
            foreground=TEXT_DIM,
            width=10
        ).pack(
            side="left"
        )

        self.output_folder_entry = ttk.Entry(
            folder_row,
            textvariable=self.output_folder_var
        )

        self.output_folder_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        ttk.Button(
            folder_row,
            text="CHOOSE FOLDER",
            command=self.choose_output_folder
        ).pack(
            side="left",
            padx=(10, 0)
        )

        name_row = ttk.Frame(
            output_frame
        )

        name_row.pack(
            fill="x",
            pady=(8, 0)
        )

        ttk.Label(
            name_row,
            text="FILE NAME",
            foreground=TEXT_DIM,
            width=10
        ).pack(
            side="left"
        )

        self.output_name_entry = ttk.Entry(
            name_row,
            textvariable=self.output_name_var
        )

        self.output_name_entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        ttk.Label(
            name_row,
            text=".mkv / .mp4 / .mov",
            foreground=TEXT_DIM,
            font=("Cascadia Mono", 8)
        ).pack(
            side="left",
            padx=(10, 0)
        )

        settings = ttk.Frame(
            output_frame
        )

        settings.pack(
            fill="x",
            pady=(10, 0)
        )

        ttk.Label(
            settings,
            text="ENCODING QUALITY"
        ).pack(
            side="left"
        )

        quality_box = ttk.Combobox(
            settings,
            textvariable=self.quality_var,
            values=list(QUALITY_PRESETS),
            state="readonly",
            width=12
        )

        quality_box.pack(
            side="left",
            padx=10
        )

        quality_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.update_size_estimate()
        )

        ttk.Label(
            settings,
            textvariable=self.size_estimate_var,
            foreground=TEXT_DIM
        ).pack(
            side="left",
            padx=(10, 0)
        )

        # ====================================================
        # EXPORT INFORMATION
        # In the quality row, at the right: no extra line.
        # ====================================================

        ttk.Label(
            settings,
            textvariable=self.export_info_var,
            foreground=TEXT_DIM,
            font=("Cascadia Mono", 9)
        ).pack(
            side="right"
        )

        # Cut list file (.fscuts.json): the user chooses.
        cut_list_row = ttk.Frame(
            output_frame
        )

        cut_list_row.pack(
            fill="x",
            pady=(8, 0)
        )

        ttk.Checkbutton(
            cut_list_row,
            text="ALSO SAVE THE CUT LIST FILE (.fscuts.json)",
            variable=self.save_cut_list_var
        ).pack(
            side="left"
        )

        cut_list_info = tk.Label(
            cut_list_row,
            text="(i)",
            bg=BG,
            fg=GREEN,
            font=("Cascadia Mono", 9, "bold"),
            cursor="question_arrow"
        )

        cut_list_info.pack(
            side="left",
            padx=(8, 0)
        )

        self.add_tooltip(
            cut_list_info,
            CUT_LIST_HELP
        )

        # ====================================================
        # BOTTOM STATUS BAR
        # ====================================================

        bottom = tk.Frame(
            root_frame,
            bg="#050805",
            highlightthickness=1,
            highlightbackground=BORDER
        )

        bottom.pack(
            side="bottom",
            fill="x"
        )

        self.progress = ttk.Progressbar(
            bottom,
            maximum=100,
            style="Horizontal.TProgressbar"
        )

        self.progress.pack(
            fill="x"
        )

        status_row = tk.Frame(
            bottom,
            bg="#050805"
        )

        status_row.pack(
            fill="x",
            padx=12,
            pady=8
        )

        self.status_label = tk.Label(
            status_row,
            textvariable=self.status_var,
            bg="#050805",
            fg=GREEN,
            anchor="w",
            font=("Cascadia Mono", 9)
        )

        self.status_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        tk.Label(
            status_row,
            textvariable=self.ffmpeg_status,
            bg="#050805",
            fg=GREEN_DIM,
            font=("Cascadia Mono", 8)
        ).pack(
            side="left",
            padx=8
        )

        tk.Label(
            status_row,
            textvariable=self.ffprobe_status,
            bg="#050805",
            fg=GREEN_DIM,
            font=("Cascadia Mono", 8)
        ).pack(
            side="left",
            padx=8
        )

        tk.Label(
            status_row,
            textvariable=self.mpv_status,
            bg="#050805",
            fg=GREEN_DIM,
            font=("Cascadia Mono", 8)
        ).pack(
            side="left",
            padx=8
        )

        # One button: EXPORT (gray / green) or CANCEL (red).
        # See set_export_button.
        self.export_button = ttk.Button(
            status_row,
            command=self.export_button_clicked
        )

        self.export_button.pack(
            side="right"
        )

        self.set_export_button("no_media")

    # ========================================================
    # MOUSE WHEEL
    # ========================================================

    def mousewheel(self, event):

        try:

            self.main_canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        except Exception:

            pass

    # ========================================================
    # INPUT
    # ========================================================

    def choose_input(self):

        path = filedialog.askopenfilename(
            title="Select Video",
            filetypes=[
                (
                    "Common video files",
                    SUPPORTED_VIDEO_TYPES
                ),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        self.input_file = path

        self.input_entry.configure(
            state="normal"
        )

        self.input_entry.delete(
            0,
            tk.END
        )

        self.input_entry.insert(
            0,
            path
        )

        self.input_entry.configure(
            state="readonly"
        )

        # Default output: same folder, "<name>-fs.mkv".
        # The user can change both fields.
        self.output_folder_var.set(
            os.path.dirname(path)
        )

        self.output_name_var.set(
            self.default_output_name(path)
        )

        self.output_file = ""

        self.cuts.clear()
        self.refresh_cut_list()

        self.duration = 0.0
        self.start_time = 0.0
        self.end_time = 0.0

        self.show_preview_message(
            "READING MEDIA..."
        )

        self.cut_undo.clear()
        self.pending_cut_mark = None
        self.player_position = None

        if self.player_ready:

            self.player_command(
                ["loadfile", path, "replace"]
            )

            self.player_command(
                ["set_property", "pause", True]
            )

        self.status_var.set(
            "PROBING MEDIA STREAMS..."
        )

        self.export_info_var.set(
            "EXPORT IDLE"
        )

        # Gray until probe_media reports "media_loaded".
        if not self.export_is_running():

            self.set_export_button("no_media")

        threading.Thread(
            target=self.probe_media,
            daemon=True
        ).start()

    def choose_output_folder(self):

        folder = filedialog.askdirectory(
            title="Folder for the Family-Safe Video",
            initialdir=self.output_folder_var.get() or None,
            mustexist=True
        )

        if folder:

            self.output_folder_var.set(
                os.path.normpath(folder)
            )

    @staticmethod
    def default_output_name(input_path):

        """Default output file name: "<input name>-fs.mkv"."""

        stem = os.path.splitext(
            os.path.basename(input_path or "")
        )[0]

        return f"{stem}-fs.mkv"

    @staticmethod
    def build_output_path(folder, name):

        """
        Join the output folder and the file name.
        Returns (path, "") or ("", error text).
        - The name must not be empty, and must not contain
          a folder or a character that Windows does not allow.
        - No extension, or an unknown one: ".mkv" is added.
        """

        folder = (folder or "").strip()
        name = (name or "").strip().rstrip(". ")

        if not folder:
            return "", "Choose an output folder."

        if not name:
            return "", "Type an output file name."

        bad = set('<>:"/\\|?*')

        if any(
            char in bad or ord(char) < 32
            for char in name
        ):
            return "", (
                "The file name must not contain "
                '< > : " / \\ | ? *'
            )

        extension = os.path.splitext(name)[1].lower()

        if extension not in (".mkv", ".mp4", ".mov", ".m4v"):
            name += ".mkv"

        return os.path.join(folder, name), ""

    # ========================================================
    # PROBE
    # ========================================================

    def probe_media(self):

        ffprobe = self.find_ffprobe()

        if not ffprobe:

            self.ui_queue.put(
                (
                    "error",
                    "ffprobe.exe was not found."
                )
            )

            return

        command = [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            self.input_file
        ]

        try:

            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                **self.subprocess_kwargs()
            )

            if result.returncode != 0:

                raise RuntimeError(
                    result.stderr.strip()
                    or "ffprobe failed."
                )

            info = json.loads(
                result.stdout
            )

            self.media_info = info

            format_info = info.get(
                "format",
                {}
            )

            duration = float(
                format_info.get(
                    "duration",
                    0
                )
            )

            streams = info.get(
                "streams",
                []
            )

            self.audio_streams = [
                s for s in streams
                if s.get("codec_type") == "audio"
            ]

            self.subtitle_streams = [
                s for s in streams
                if s.get("codec_type") == "subtitle"
            ]

            self.attachment_streams = [
                s for s in streams
                if s.get("codec_type") == "attachment"
            ]

            self.video_info = self.video_stream_info(
                info
            )

            self.duration = duration

            self.start_time = 0.0
            self.end_time = duration

            self.ui_queue.put(
                (
                    "media_loaded",
                    {
                        "duration": duration,
                        "audio": len(
                            self.audio_streams
                        ),
                        "subtitles": len(
                            self.subtitle_streams
                        ),
                        "attachments": len(
                            self.attachment_streams
                        )
                    }
                )
            )

            self.request_preview(0)

        except Exception as exc:

            self.ui_queue.put(
                (
                    "error",
                    f"Could not read media information:\n\n{exc}"
                )
            )

    # ========================================================
    # TIME
    # ========================================================

    @staticmethod
    def format_time(seconds):

        seconds = max(
            0.0,
            float(seconds)
        )

        hours = int(
            seconds // 3600
        )

        minutes = int(
            (seconds % 3600) // 60
        )

        secs = seconds % 60

        return (
            f"{hours:02d}:"
            f"{minutes:02d}:"
            f"{secs:06.3f}"
        )

    @staticmethod
    def format_duration_short(seconds):

        seconds = max(
            0,
            int(seconds)
        )

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours > 0:

            return (
                f"{hours}h "
                f"{minutes:02d}m "
                f"{secs:02d}s"
            )

        if minutes > 0:

            return (
                f"{minutes}m "
                f"{secs:02d}s"
            )

        return f"{secs}s"

    # ========================================================
    # TIMELINE
    # ========================================================

    def on_timeline_resize(self, event=None):

        self.draw_timeline()

    def timeline_x_from_time(self, seconds):

        if self.duration <= 0:
            return 20

        left = 20

        right = max(
            left + 1,
            self.timeline.winfo_width() - 20
        )

        ratio = (
            seconds / self.duration
        )

        return (
            left
            + ratio * (right - left)
        )

    def timeline_time_from_x(self, x):

        left = 20

        right = max(
            left + 1,
            self.timeline.winfo_width() - 20
        )

        x = max(
            left,
            min(right, x)
        )

        ratio = (
            x - left
        ) / (right - left)

        return (
            ratio * self.duration
        )

    def draw_timeline(self):

        self.timeline.delete(
            "all"
        )

        width = max(
            1,
            self.timeline.winfo_width()
        )

        self.timeline.create_rectangle(
            20,
            30,
            width - 20,
            60,
            fill="#152119",
            outline="#31533C"
        )

        if self.duration <= 0:

            self.timeline.create_text(
                width / 2,
                45,
                text="LOAD MEDIA",
                fill=TEXT_DIM,
                font=("Cascadia Mono", 9)
            )

            return

        # ----------------------------------------------------
        # CUTS
        # ----------------------------------------------------

        selected_cut = getattr(self, "selected_cut", None)

        for index, (start, end) in enumerate(self.cuts):

            x1 = self.timeline_x_from_time(
                start
            )

            x2 = self.timeline_x_from_time(
                end
            )

            if index == selected_cut:

                # The cut selected in the 03 // CUTS list.
                self.timeline.create_rectangle(
                    x1,
                    26,
                    x2,
                    64,
                    fill="#A8283A",
                    outline=CUT_MARK,
                    width=2
                )

            else:

                self.timeline.create_rectangle(
                    x1,
                    30,
                    x2,
                    60,
                    fill="#561B24",
                    outline=RED
                )

        # ----------------------------------------------------
        # HANDLES
        # ----------------------------------------------------

        sx = self.timeline_x_from_time(
            self.start_time
        )

        ex = self.timeline_x_from_time(
            self.end_time
        )

        self.timeline.create_line(
            sx,
            15,
            sx,
            75,
            fill=GREEN,
            width=3
        )

        self.timeline.create_oval(
            sx - 7,
            22,
            sx + 7,
            36,
            fill=GREEN,
            outline=WHITE
        )

        self.timeline.create_line(
            ex,
            15,
            ex,
            75,
            fill=RED,
            width=3
        )

        self.timeline.create_oval(
            ex - 7,
            54,
            ex + 7,
            68,
            fill=RED,
            outline=WHITE
        )

        # ----------------------------------------------------
        # TIME LABELS
        # ----------------------------------------------------

        self.timeline.create_text(
            20,
            10,
            anchor="w",
            text=self.format_time(0),
            fill=TEXT_DIM,
            font=("Cascadia Mono", 8)
        )

        self.timeline.create_text(
            width - 20,
            10,
            anchor="e",
            text=self.format_time(
                self.duration
            ),
            fill=TEXT_DIM,
            font=("Cascadia Mono", 8)
        )

        # ----------------------------------------------------
        # CURRENT MARKER
        # ----------------------------------------------------

        current = (
            self.start_time
            if self.active_handle == "start"
            else self.end_time
        )

        cx = self.timeline_x_from_time(
            current
        )

        self.timeline.create_line(
            cx,
            5,
            cx,
            75,
            fill=WHITE,
            width=1,
            dash=(3, 3)
        )

        self.draw_cut_mark()

        self.draw_playhead()

    def draw_cut_mark(self):

        """Yellow line where C was pressed (waiting mark)."""

        self.timeline.delete(
            "cut_mark"
        )

        mark = getattr(self, "pending_cut_mark", None)

        if self.duration <= 0 or mark is None:
            return

        x = self.timeline_x_from_time(
            min(mark, self.duration)
        )

        self.timeline.create_line(
            x,
            4,
            x,
            86,
            fill=CUT_MARK,
            width=2,
            dash=(6, 3),
            tags="cut_mark"
        )

        self.timeline.create_text(
            x + 4,
            80,
            text="C",
            anchor="w",
            fill=CUT_MARK,
            font=("Cascadia Mono", 8, "bold"),
            tags="cut_mark"
        )

    def draw_playhead(self):

        """Draw only the player position line (B-27)."""

        self.timeline.delete(
            "playhead"
        )

        if (
            self.duration <= 0
            or self.player_position is None
        ):
            return

        x = self.timeline_x_from_time(
            min(
                self.player_position,
                self.duration
            )
        )

        self.timeline.create_line(
            x,
            8,
            x,
            82,
            fill=PLAYHEAD,
            width=2,
            tags="playhead"
        )

        self.timeline.create_polygon(
            x - 6,
            2,
            x + 6,
            2,
            x,
            10,
            fill=PLAYHEAD,
            outline="",
            tags="playhead"
        )

    def nearest_handle(self, x):

        sx = self.timeline_x_from_time(
            self.start_time
        )

        ex = self.timeline_x_from_time(
            self.end_time
        )

        if abs(x - sx) <= 12:
            return "start"

        if abs(x - ex) <= 12:
            return "end"

        return (
            "start"
            if abs(x - sx) <= abs(x - ex)
            else "end"
        )

    def set_handle_from_x(self, x):

        if self.duration <= 0:
            return

        seconds = self.timeline_time_from_x(
            x
        )

        if self.active_handle == "start":

            seconds = min(
                seconds,
                self.end_time - 0.01
            )

            self.start_time = max(
                0,
                seconds
            )

        else:

            seconds = max(
                seconds,
                self.start_time + 0.01
            )

            self.end_time = min(
                self.duration,
                seconds
            )

        self.update_handle_labels()
        self.draw_timeline()

        self.request_preview(
            seconds
        )

    def timeline_mouse_down(self, event):

        if self.duration <= 0:
            return

        self.timeline.focus_set()

        self.active_handle = (
            self.nearest_handle(
                event.x
            )
        )

        self.dragging = True

        self.set_handle_from_x(
            event.x
        )

    def timeline_mouse_drag(self, event):

        if self.dragging:

            self.set_handle_from_x(
                event.x
            )

    def timeline_mouse_up(self, event):

        was_dragging = self.dragging

        self.dragging = False

        # While dragging, the player seeks to key frames
        # (fast). Now go to the exact time.
        if was_dragging and self.duration > 0:

            self.request_preview(
                self.start_time
                if self.active_handle == "start"
                else self.end_time
            )

    def timeline_mouse_move(self, event):

        if self.duration <= 0:
            return

        sx = self.timeline_x_from_time(
            self.start_time
        )

        ex = self.timeline_x_from_time(
            self.end_time
        )

        if (
            abs(event.x - sx) <= 10
            or abs(event.x - ex) <= 10
        ):

            self.timeline.configure(
                cursor="hand2"
            )

        else:

            self.timeline.configure(
                cursor="arrow"
            )

    def keyboard_move(self, amount):

        if self.duration <= 0:
            return

        if self.active_handle == "start":

            self.start_time = max(
                0,
                min(
                    self.end_time - 0.01,
                    self.start_time + amount
                )
            )

            current = self.start_time

        else:

            self.end_time = min(
                self.duration,
                max(
                    self.start_time + 0.01,
                    self.end_time + amount
                )
            )

            current = self.end_time

        self.update_handle_labels()
        self.draw_timeline()

        self.request_preview(
            current
        )

    def update_handle_labels(self):

        self.start_var.set(
            self.format_time(
                self.start_time
            )
        )

        self.end_var.set(
            self.format_time(
                self.end_time
            )
        )

        current = (
            self.start_time
            if self.active_handle == "start"
            else self.end_time
        )

        self.current_time_var.set(
            self.format_time(
                current
            )
        )

    # ========================================================
    # PREVIEW
    # ========================================================

    def request_preview(self, seconds):

        if not self.input_file:
            return

        # B-27: the player is off during an export. Do not
        # start the PNG preview (FFmpeg) then.
        if self.player_resume_position is not None:
            return

        # B-27: with mpv, the player shows the frame.
        # The PNG preview below is only the fallback.
        if self.player_ready:

            self.step_target = None

            self.player_seek(
                seconds,
                exact=not self.dragging
            )

            return

        if self.preview_job:

            try:

                self.root.after_cancel(
                    self.preview_job
                )

            except Exception:

                pass

        self.preview_job = self.root.after(
            300,
            lambda: self.generate_preview(
                seconds
            )
        )

    @staticmethod
    def preview_dir():

        """
        Folder for the PNG preview (only used when mpv does not
        work): %LOCALAPPDATA%\\Temp\\FamilySafeCutter\\preview.
        """

        return os.path.join(
            tempfile.gettempdir(),
            "FamilySafeCutter",
            "preview"
        )

    def generate_preview(self, seconds):

        self.preview_job = None

        ffmpeg = self.find_ffmpeg()

        if not ffmpeg:
            return

        if self.preview_process:

            try:

                self.preview_process.kill()

            except Exception:

                pass

        # Not next to the video: in the user's temp folder
        # (AppData), deleted when the app closes.
        temp_dir = self.preview_dir()

        try:

            os.makedirs(
                temp_dir,
                exist_ok=True
            )

        except Exception:

            return

        preview_path = os.path.join(
            temp_dir,
            "preview.png"
        )

        command = [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",

            "-ss",
            f"{seconds:.3f}",

            "-i",
            self.input_file,

            "-frames:v",
            "1",

            "-vf",
            "scale=900:-2",

            "-y",
            preview_path
        ]

        def wait_for_preview():

            try:

                self.preview_process.wait()

                if (
                    self.preview_process.returncode == 0
                    and os.path.exists(
                        preview_path
                    )
                ):

                    self.ui_queue.put(
                        (
                            "preview",
                            preview_path
                        )
                    )

            except Exception:

                pass

        try:

            self.preview_process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                **self.subprocess_kwargs()
            )

            threading.Thread(
                target=wait_for_preview,
                daemon=True
            ).start()

        except Exception:

            pass

    def show_preview_message(self, text):

        self.preview_label.configure(
            image="",
            text=text
        )

        self.preview_label.place(
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1
        )

        self.preview_label.lift()

    def hide_preview_message(self):

        self.preview_label.place_forget()

    def show_preview(self, path):

        try:

            image = tk.PhotoImage(
                file=path
            )

            self.preview_image = image

            self.preview_label.configure(
                image=image,
                text=""
            )

        except Exception as exc:

            self.preview_label.configure(
                image="",
                text=f"PREVIEW ERROR\n{exc}"
            )

    # ========================================================
    # CUT MANAGEMENT
    # ========================================================

    def normalize_cuts(self):

        if not self.cuts:
            return []

        sorted_cuts = sorted(
            self.cuts,
            key=lambda x: x[0]
        )

        merged = [
            list(sorted_cuts[0])
        ]

        for start, end in sorted_cuts[1:]:

            previous = merged[-1]

            if start <= previous[1]:

                previous[1] = max(
                    previous[1],
                    end
                )

            else:

                merged.append(
                    [start, end]
                )

        return [
            tuple(item)
            for item in merged
        ]

    def add_current_cut(self):

        if self.duration <= 0:

            messagebox.showerror(
                "NO MEDIA",
                "Load a video first."
            )

            return

        if self.end_time <= self.start_time:

            messagebox.showerror(
                "INVALID RANGE",
                "END must be after START."
            )

            return

        # ESC (undo) puts this list back.
        self.cut_undo.append(
            list(self.cuts)
        )

        self.cuts.append(
            (
                self.start_time,
                self.end_time
            )
        )

        self.cuts = self.normalize_cuts()

        self.refresh_cut_list()
        self.draw_timeline()

        index = len(self.cuts) - 1

        if index >= 0:

            self.cut_list.selection_clear(
                0,
                tk.END
            )

            self.cut_list.selection_set(
                index
            )

            self.cut_list.see(
                index
            )

        self.status_var.set(
            "CUT ADDED // "
            f"{self.format_time(self.start_time)}"
            " → "
            f"{self.format_time(self.end_time)}"
        )

        next_start = min(
            self.end_time + 0.01,
            self.duration
        )

        self.start_time = next_start
        self.end_time = self.duration

        self.active_handle = "start"

        self.update_handle_labels()
        self.draw_timeline()

    def refresh_cut_list(self):

        # The list is new: no cut is selected.
        self.selected_cut = None

        self.cut_list.delete(
            0,
            tk.END
        )

        for number, (start, end) in enumerate(
            self.cuts,
            1
        ):

            self.cut_list.insert(
                tk.END,
                (
                    f"[{number:02d}]  "
                    f"{self.format_time(start)}"
                    f"  →  "
                    f"{self.format_time(end)}"
                )
            )

        # The cuts changed: the red overlay must update.
        self.overlay_dirty = True
        self.update_cut_overlay()

        # The kept duration changed: so did the expected size.
        self.update_size_estimate()

    def remove_selected_cut(self):

        selected = list(
            self.cut_list.curselection()
        )

        if not selected:
            return

        for index in reversed(selected):

            del self.cuts[index]

        self.cut_undo.clear()

        self.refresh_cut_list()
        self.draw_timeline()

        self.status_var.set(
            "SELECTED CUT REMOVED"
        )

    def clear_cuts(self):

        if not self.cuts:
            return

        answer = messagebox.askyesno(
            "CLEAR CUTS",
            "Remove all cuts?"
        )

        if not answer:
            return

        self.cuts.clear()

        self.cut_undo.clear()

        self.refresh_cut_list()
        self.draw_timeline()

        self.status_var.set(
            "ALL CUTS CLEARED"
        )

    # ========================================================
    # PLAYER (B-27)
    # ========================================================
    #
    # mpv.exe (in assets/) draws the video, with sound and
    # subtitles, into self.video_frame (option --wid).
    # The app controls mpv with JSON commands on a Windows
    # named pipe (mpv option --input-ipc-server).
    #
    # Only ONE thread (player_ipc_loop) reads and writes the
    # pipe. The main thread puts commands into
    # self.player_commands. The player thread sends
    # "player_ready", "player_state" and "player_error" to
    # self.ui_queue. It never touches Tk widgets.

    def find_mpv(self):

        return self.find_executable(
            "mpv"
        )

    @staticmethod
    def player_pipe_name(pid):

        return (
            "\\\\.\\pipe\\familysafecutter-"
            + str(pid)
        )

    @staticmethod
    def build_player_command(mpv, wid, pipe_name):

        """The command line that starts the embedded mpv."""

        return [
            mpv,

            # Draw into our window.
            f"--wid={wid}",

            # Ignore the user's own mpv settings and scripts.
            "--no-config",
            "--load-scripts=no",
            "--ytdl=no",

            # Wait for files; keep the last frame at the end.
            "--idle=yes",
            "--force-window=yes",
            "--keep-open=always",
            "--pause",

            # No mpv keys, mouse or on-screen controls:
            # the app handles all keys.
            "--no-terminal",
            "--osc=no",
            "--osd-level=1",
            "--input-default-bindings=no",
            "--input-vo-keyboard=no",
            "--input-cursor=no",
            "--cursor-autohide=no",

            # Exact frame seeks. Always show the first subtitle
            # track (with "auto", mpv shows only tracks with the
            # "default" flag).
            "--hr-seek=yes",
            "--sid=1",
            "--hwdec=auto-safe",

            "--osd-font=Cascadia Mono",

            f"--input-ipc-server={pipe_name}"
        ]

    @staticmethod
    def build_ipc_command(args, request_id):

        """
        One mpv JSON IPC command as bytes (one line).
        args is a list (["seek", "12.000", "absolute"])
        or a dict with named arguments ({"name": ...}).
        """

        return (
            json.dumps(
                {
                    "command": args,
                    "request_id": request_id
                }
            )
            + "\n"
        ).encode("utf-8")

    @staticmethod
    def coalesce_player_commands(commands):

        """
        Keep only the last "seek" of a group of commands.
        A mouse drag makes many seeks; only the last one
        matters. Other commands keep their order.
        """

        def is_seek(command):

            return (
                isinstance(command, list)
                and bool(command)
                and command[0] == "seek"
            )

        seek_positions = [
            index
            for index, command in enumerate(commands)
            if is_seek(command)
        ]

        if len(seek_positions) <= 1:
            return list(commands)

        last_seek = seek_positions[-1]

        return [
            command
            for index, command in enumerate(commands)
            if not is_seek(command)
            or index == last_seek
        ]

    @staticmethod
    def cut_key_action(
        key,
        pending_mark,
        position,
        duration,
        minimum=0.01
    ):

        """
        Logic of the cut keys C, X and V.
        - C, no mark      -> ("mark", position)
        - C, with a mark  -> ("cut", (first, second)), sorted
        - X               -> ("cut", (mark, position)) when the
                             mark is left of the playhead,
                             else ("cut", (0.0, position))
        - V               -> ("cut", (position, mark)) when the
                             mark is right of the playhead,
                             else ("cut", (position, duration))
        - A range shorter than minimum -> ("ignore", pending_mark)
        The position is kept between 0 and duration.
        """

        position = min(
            max(0.0, position),
            duration
        )

        if key == "c":

            if pending_mark is None:

                return (
                    "mark",
                    position
                )

            value = (
                min(pending_mark, position),
                max(pending_mark, position)
            )

        elif key == "x":

            left = 0.0

            if (
                pending_mark is not None
                and pending_mark < position
            ):
                left = pending_mark

            value = (left, position)

        else:

            right = duration

            if (
                pending_mark is not None
                and pending_mark > position
            ):
                right = pending_mark

            value = (position, right)

        if value[1] - value[0] < minimum:

            return (
                "ignore",
                pending_mark
            )

        return (
            "cut",
            value
        )

    @staticmethod
    def frame_step_target(
        position,
        fps,
        frames,
        duration
    ):

        """
        Time of the frame `frames` frames after (or before,
        if negative) the frame at `position`. It uses the
        frame grid n / fps, so the result is a frame start.
        The result stays inside 0 and the duration.
        """

        if not fps or fps <= 0:
            fps = 25.0

        frame = round(position * fps) + frames

        frame = max(0, frame)

        target = frame / fps

        if duration > 0:

            target = min(
                target,
                duration
            )

        return target

    def cut_at(self, position):

        """Index of the cut that contains position, or None."""

        if position is None:
            return None

        for index, (start, end) in enumerate(
            self.cuts
        ):

            if start <= position < end:
                return index

        return None

    @staticmethod
    def player_environment():

        """
        Environment for mpv. The app window uses Windows
        display scaling ("DPI unaware"). mpv is DPI aware, so
        at 125 % or 150 % scaling its picture is too big and
        moved inside our frame. The compatibility layer
        DPIUNAWARE makes mpv use the same scaling as the app.
        """

        env = dict(os.environ)

        env["__COMPAT_LAYER"] = "DPIUNAWARE"

        return env

    def start_player(self):

        mpv = self.find_mpv()

        if not mpv or os.name != "nt":

            self.mpv_status.set(
                "MPV  ● MISSING"
            )

            return

        self.root.update_idletasks()

        pipe_name = self.player_pipe_name(
            os.getpid()
        )

        command = self.build_player_command(
            mpv,
            self.video_frame.winfo_id(),
            pipe_name
        )

        try:

            self.player_process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                env=self.player_environment(),
                **self.subprocess_kwargs()
            )

        except Exception:

            self.player_process = None

            self.mpv_status.set(
                "MPV  ● ERROR"
            )

            return

        self.mpv_status.set(
            "MPV  ● STARTING"
        )

        self.player_thread = threading.Thread(
            target=self.player_ipc_loop,
            args=(
                pipe_name,
                self.player_process
            ),
            daemon=True
        )

        self.player_thread.start()

    def player_ipc_loop(self, pipe_name, process):

        """Worker thread: the only user of the mpv pipe."""

        pipe = None

        deadline = time.monotonic() + 10

        while pipe is None:

            if (
                self.player_stop.is_set()
                or process.poll() is not None
            ):

                self.ui_queue.put(
                    (
                        "player_error",
                        "mpv stopped before it was ready."
                    )
                )

                return

            try:

                pipe = open(
                    pipe_name,
                    "r+b",
                    buffering=0
                )

            except OSError:

                if time.monotonic() > deadline:

                    self.ui_queue.put(
                        (
                            "player_error",
                            "No connection to mpv."
                        )
                    )

                    return

                time.sleep(0.05)

        buffer = b""
        request_id = 0

        def request(args):

            nonlocal buffer, request_id

            request_id += 1

            pipe.write(
                self.build_ipc_command(
                    args,
                    request_id
                )
            )

            # mpv also sends events. Read lines until the
            # reply to this request comes.
            while True:

                while b"\n" not in buffer:

                    chunk = pipe.read(65536)

                    if not chunk:

                        raise EOFError(
                            "mpv closed the connection."
                        )

                    buffer += chunk

                line, buffer = buffer.split(
                    b"\n",
                    1
                )

                try:

                    reply = json.loads(line)

                except ValueError:

                    continue

                if reply.get("request_id") == request_id:
                    return reply

        self.ui_queue.put(
            (
                "player_ready",
                None
            )
        )

        last_state = None

        try:

            while not self.player_stop.is_set():

                commands = []

                try:

                    commands.append(
                        self.player_commands.get(
                            timeout=PLAYER_POLL_INTERVAL
                        )
                    )

                    while True:

                        commands.append(
                            self.player_commands.get_nowait()
                        )

                except queue.Empty:

                    pass

                for command in self.coalesce_player_commands(
                    commands
                ):

                    if command == ["quit"]:

                        # mpv closes the pipe; that is not
                        # an error. End the thread quietly.
                        try:

                            request(command)

                        except Exception:

                            pass

                        return

                    request(command)

                position = request(
                    ["get_property", "time-pos"]
                ).get("data")

                paused = request(
                    ["get_property", "pause"]
                ).get("data")

                fps = request(
                    ["get_property", "container-fps"]
                ).get("data")

                state = (
                    position,
                    paused,
                    fps
                )

                if state != last_state:

                    last_state = state

                    self.ui_queue.put(
                        (
                            "player_state",
                            {
                                "position": position,
                                "paused": paused,
                                "fps": fps
                            }
                        )
                    )

        except Exception as exc:

            if not self.player_stop.is_set():

                self.ui_queue.put(
                    (
                        "player_error",
                        str(exc)
                    )
                )

        finally:

            try:

                pipe.close()

            except Exception:

                pass

    def stop_player(self):

        """Close mpv (main thread, when the app closes)."""

        process = self.player_process

        if not process:
            return

        if self.player_ready:

            self.player_commands.put(
                ["quit"]
            )

            if self.player_thread:

                self.player_thread.join(
                    timeout=1.5
                )

        self.player_stop.set()

        self.player_ready = False

        try:

            process.wait(timeout=1)

        except Exception:

            try:

                process.kill()
                process.wait(timeout=5)

            except Exception:

                pass

        self.player_process = None

    def player_command(self, args):

        """Send a command to mpv (thread safe)."""

        if self.player_ready:

            self.player_commands.put(
                args
            )

    def player_seek(self, seconds, exact=True):

        self.player_command(
            [
                "seek",
                f"{max(0.0, seconds):.6f}",
                (
                    "absolute+exact"
                    if exact
                    else "absolute+keyframes"
                )
            ]
        )

    def player_offline_message(self):

        if self.player_ready:

            self.status_var.set(
                "LOAD A VIDEO FIRST"
            )

        else:

            self.status_var.set(
                "PLAYER OFFLINE // "
                "mpv.exe NOT FOUND OR NOT STARTED"
            )

    def export_is_running(self):

        return bool(
            self.worker
            and self.worker.is_alive()
        )

    def player_has_media(self):

        if self.export_is_running():

            self.status_var.set(
                "EXPORT RUNNING // PLAYER IS OFF TO SAVE MEMORY"
            )

            return False

        if (
            self.player_ready
            and self.duration > 0
        ):
            return True

        self.player_offline_message()

        return False

    # --------------------------------------------------------
    # PLAYER: FREE MEMORY DURING EXPORT
    # --------------------------------------------------------

    @staticmethod
    def build_resume_command(path, position):

        """
        mpv command: load the video again, paused, at
        `position` seconds (one command, named arguments).
        """

        return {
            "name": "loadfile",
            "url": path,
            "flags": "replace",
            "options": (
                f"start={max(0.0, position):.6f},"
                "pause=yes"
            )
        }

    def unload_player_for_export(self):

        """
        The export can need more than 1 GB of memory, and
        mpv uses about 250 MB (renderer, decoder, buffers).
        Only unloading the file frees about 10 % of that, so
        mpv closes during the export and starts again after
        it, at the same frame.
        """

        if not (
            self.player_ready
            and self.input_file
        ):
            return

        position = self.player_position or 0.0

        # Go back to the start of the frame on the screen.
        self.player_resume_position = self.frame_step_target(
            position,
            self.player_fps,
            0,
            self.duration
        )

        self.pending_cut_mark = None

        self.overlay_cut = None
        self.overlay_dirty = True

        self.stop_player()

        self.mpv_status.set(
            "MPV  ● OFF (EXPORT)"
        )

        self.show_preview_message(
            "EXPORTING // PLAYER IS OFF TO SAVE MEMORY"
        )

    def reload_player_after_export(self):

        """
        Start mpv again. on_player_ready loads the video at
        player_resume_position.
        """

        if self.player_resume_position is None:
            return

        # Fresh stop flag and command queue for the new mpv.
        self.player_stop = threading.Event()
        self.player_commands = queue.Queue()

        self.show_preview_message(
            "STARTING PLAYER..."
        )

        self.start_player()

        if self.player_process is None:

            self.player_resume_position = None

    # --------------------------------------------------------
    # PLAYER: QUEUE MESSAGES (main thread)
    # --------------------------------------------------------

    def on_player_ready(self):

        self.player_ready = True

        self.mpv_status.set(
            "MPV  ● ONLINE"
        )

        # A video was opened before mpv was ready, or mpv
        # starts again after an export.
        if self.input_file:

            if self.player_resume_position is not None:

                self.player_command(
                    self.build_resume_command(
                        self.input_file,
                        self.player_resume_position
                    )
                )

            else:

                self.player_command(
                    ["loadfile", self.input_file, "replace"]
                )

            if self.duration > 0:

                self.hide_preview_message()

        self.player_resume_position = None

        self.overlay_dirty = True

    def on_player_state(self, value):

        position = value.get(
            "position"
        )

        self.player_paused = bool(
            value.get("paused")
        )

        if value.get("fps"):

            self.player_fps = float(
                value["fps"]
            )

        if position is None:
            return

        self.player_position = float(
            position
        )

        self.player_time_var.set(
            "PLAYHEAD // "
            + self.format_time(
                self.player_position
            )
            + (
                "  // PAUSED"
                if self.player_paused
                else "  // PLAYING"
            )
        )

        self.draw_playhead()

        self.update_cut_overlay()

    def on_player_error(self, text):

        self.player_ready = False

        self.mpv_status.set(
            "MPV  ● ERROR"
        )

        self.status_var.set(
            "PLAYER ERROR // FRAME PREVIEW ONLY"
        )

        if self.input_file:

            self.show_preview_message(
                "PLAYER ERROR // "
                "MOVE A HANDLE FOR A FRAME PREVIEW"
            )

    # --------------------------------------------------------
    # PLAYER: RED CUT OVERLAY
    # --------------------------------------------------------

    def build_cut_overlay(self, index, width, height):

        """
        mpv osd-overlay command: a transparent red box over
        the whole player and the cut number. ASS colors are
        &HBBGGRR&. Alpha &HA0& is about 37 % visible.
        """

        start, end = self.cuts[index]

        width = max(1, int(width))
        height = max(1, int(height))

        text = (
            f"CUT {index + 1:02d}  //  "
            f"{self.format_time(start)}"
            " → "
            f"{self.format_time(end)}"
        )

        box = (
            "{\\an7\\pos(0,0)\\bord0\\shad0"
            "\\1c&H3C3CFF&\\1a&HA0&\\p1}"
            f"m 0 0 l {width} 0 {width} {height} 0 {height}"
            "{\\p0}"
        )

        border = (
            "{\\an7\\pos(0,0)\\bord0\\shad0"
            "\\1c&H6452FF&\\1a&H00&\\p1}"
            f"m 0 0 l {width} 0 {width} {height} 0 {height} "
            f"m 6 6 l 6 {height - 6} {width - 6} {height - 6} "
            f"{width - 6} 6"
            "{\\p0}"
        )

        label = (
            "{\\an7\\pos(20,16)\\fnCascadia Mono\\fs22\\b1"
            "\\bord2\\shad0\\3c&H000000&\\1c&H6452FF&}"
            + text
        )

        return {
            "name": "osd-overlay",
            "id": 1,
            "format": "ass-events",
            "data": "\n".join(
                [box, border, label]
            ),
            "res_x": width,
            "res_y": height,
            "z": 0
        }

    @staticmethod
    def clear_overlay_command():

        return {
            "name": "osd-overlay",
            "id": 1,
            "format": "none",
            "data": ""
        }

    def on_video_resize(self, event=None):

        self.overlay_dirty = True
        self.update_cut_overlay()

    def update_cut_overlay(self):

        """Show or hide the red box (main thread)."""

        if not self.player_ready:
            return

        index = self.cut_at(
            self.player_position
        )

        if (
            index == self.overlay_cut
            and not self.overlay_dirty
        ):
            return

        self.overlay_cut = index
        self.overlay_dirty = False

        if index is None:

            self.player_command(
                self.clear_overlay_command()
            )

        else:

            self.player_command(
                self.build_cut_overlay(
                    index,
                    self.video_frame.winfo_width(),
                    self.video_frame.winfo_height()
                )
            )

    # --------------------------------------------------------
    # PLAYER: KEYS
    # --------------------------------------------------------

    def install_player_keys(self):

        """
        Put the bind tag "PlayerKeys" first on each widget,
        except text fields. So Space plays the video and does
        not press a focused button. Handlers return "break".
        """

        text_classes = {
            "Entry",
            "TEntry",
            "TCombobox",
            "Spinbox",
            "TSpinbox",
            "Text"
        }

        def add_tag(widget):

            if widget.winfo_class() not in text_classes:

                tags = widget.bindtags()

                if "PlayerKeys" not in tags:

                    widget.bindtags(
                        ("PlayerKeys",) + tags
                    )

            for child in widget.winfo_children():
                add_tag(child)

        add_tag(self.root)

        actions = {
            "<space>": self.toggle_play,
            "<KeyPress-f>": lambda: self.step_frame(True),
            "<KeyPress-F>": lambda: self.step_frame(True),
            "<KeyPress-d>": lambda: self.step_frame(False),
            "<KeyPress-D>": lambda: self.step_frame(False),
            "<KeyPress-c>": lambda: self.cut_key_pressed("c"),
            "<KeyPress-C>": lambda: self.cut_key_pressed("c"),
            "<KeyPress-x>": lambda: self.cut_key_pressed("x"),
            "<KeyPress-X>": lambda: self.cut_key_pressed("x"),
            "<KeyPress-v>": lambda: self.cut_key_pressed("v"),
            "<KeyPress-V>": lambda: self.cut_key_pressed("v"),
            "<KeyPress-s>": self.cycle_subtitles,
            "<KeyPress-S>": self.cycle_subtitles,
            "<Escape>": self.escape_pressed
        }

        for sequence, action in actions.items():

            def handler(event, action=action):

                action()

                return "break"

            self.root.bind_class(
                "PlayerKeys",
                sequence,
                handler
            )

    def toggle_play(self):

        if not self.player_has_media():
            return

        self.step_target = None

        self.player_command(
            ["cycle", "pause"]
        )

    def step_frame(self, forward):

        """
        D / F: one frame back / forward. An exact seek to the
        next frame time, not mpv's frame-back-step: that one is
        slow and mpv drops quick key presses. Quick presses
        start from the last target, so they add up.
        """

        if not self.player_has_media():
            return

        if self.player_position is None:
            return

        now = time.monotonic()

        if (
            self.step_target is not None
            and now - self.step_time < 0.7
        ):

            base = self.step_target

        else:

            base = self.player_position

        target = self.frame_step_target(
            base,
            self.player_fps,
            1 if forward else -1,
            self.duration
        )

        self.step_target = target
        self.step_time = now

        self.player_command(
            ["set_property", "pause", True]
        )

        self.player_seek(
            target
        )

    def cycle_subtitles(self):

        if not self.player_has_media():
            return

        self.player_command(
            ["cycle", "sub"]
        )

        self.status_var.set(
            "SUBTITLES // NEXT TRACK (OR OFF)"
        )

    def cut_key_pressed(self, key):

        """
        C: 1st press sets a mark at the playhead. 2nd press
           adds the cut between the two marks (any order).
        X: cut left of the playhead, to the mark or the start.
        V: cut right of the playhead, to the mark or the end.
        """

        if not self.player_has_media():
            return

        if self.player_position is None:
            return

        action, value = self.cut_key_action(
            key,
            self.pending_cut_mark,
            self.player_position,
            self.duration
        )

        if action == "mark":

            self.pending_cut_mark = value

            # The yellow mark line on the timeline.
            self.draw_timeline()

            self.status_var.set(
                "CUT MARK // "
                f"{self.format_time(value)}"
                " // PRESS C AT THE OTHER END (ESC = CANCEL)"
            )

            return

        if action == "ignore":

            if key == "c":
                message = (
                    "MOVE THE PLAYHEAD AWAY FROM THE MARK, "
                    "THEN PRESS C // ESC = CANCEL"
                )
            elif key == "x":
                message = "NO CUT // THE PLAYHEAD IS AT THE START"
            else:
                message = "NO CUT // THE PLAYHEAD IS AT THE END"

            self.status_var.set(message)

            return

        # A cut that used the mark ends it. X or V that did
        # not reach the mark keep it.
        if self.pending_cut_mark in value:
            self.pending_cut_mark = None

        self.start_time, self.end_time = value

        # Same checks and list update as ADD CUT.
        self.add_current_cut()

    def escape_pressed(self):

        """ESC: cancel a waiting C mark, else undo the last cut."""

        if self.pending_cut_mark is not None:

            self.pending_cut_mark = None

            self.draw_timeline()

            self.status_var.set(
                "CUT MARK CANCELLED"
            )

            return

        self.undo_last_cut()

    def undo_last_cut(self):

        """ESC: remove the cut that was added last."""

        if not self.cut_undo:

            self.status_var.set(
                "NOTHING TO UNDO"
            )

            return

        self.cuts = self.cut_undo.pop()

        self.refresh_cut_list()
        self.draw_timeline()

        self.status_var.set(
            "LAST CUT UNDONE"
        )

    def on_cut_selected(self):

        """
        A cut in the 03 // CUTS list was selected (click or
        arrow key): highlight it on the timeline and move the
        player (paused) to the start of the cut.
        """

        selected = self.cut_list.curselection()

        if not selected or selected[0] >= len(self.cuts):

            self.selected_cut = None
            self.draw_timeline()

            return

        index = selected[0]

        self.selected_cut = index

        start, end = self.cuts[index]

        self.draw_timeline()

        if self.player_ready:

            self.player_command(
                ["set_property", "pause", True]
            )

            self.player_seek(
                start
            )

            self.player_position = start
            self.draw_playhead()

            self.status_var.set(
                f"CUT {index + 1:02d} SELECTED // PLAYER AT "
                f"{self.format_time(start)}"
                " // PRESS SPACE TO PLAY"
            )

        else:

            self.request_preview(
                start
            )

    def jump_to_selected_cut(self):

        selected = self.cut_list.curselection()

        if not selected:
            return

        index = selected[0]

        if index >= len(self.cuts):
            return

        start, end = self.cuts[index]

        target = max(
            0.0,
            start - JUMP_BEFORE_CUT
        )

        if self.player_ready:

            self.player_command(
                ["set_property", "pause", True]
            )

            self.player_seek(
                target
            )

            self.status_var.set(
                f"CUT {index + 1:02d} // PLAYER AT "
                f"{self.format_time(target)}"
                " // PRESS SPACE TO PLAY"
            )

        else:

            self.request_preview(
                start
            )

    # ========================================================
    # EXPORT CALCULATIONS
    # ========================================================

    def get_crf(self):

        return str(
            QUALITY_PRESETS.get(
                self.quality_var.get(),
                QUALITY_PRESETS[DEFAULT_QUALITY]
            )
        )

    @staticmethod
    def video_stream_info(info):

        """
        From ffprobe JSON: width, height, fps and the video
        bitrate in kbit/s of the first video stream.
        A value is None when ffprobe does not give it.
        """

        streams = info.get("streams", [])

        video = next(
            (
                s for s in streams
                if s.get("codec_type") == "video"
                and not s.get(
                    "disposition", {}
                ).get("attached_pic")
            ),
            {}
        )

        def number(value):

            try:
                value = float(value)
            except (TypeError, ValueError):
                return None

            return value if value > 0 else None

        fps = None
        rate = str(video.get("avg_frame_rate") or "")

        if "/" in rate:

            top, bottom = rate.split("/", 1)
            top, bottom = number(top), number(bottom)

            if top and bottom:
                fps = top / bottom

        else:

            fps = number(rate)

        kbps = number(video.get("bit_rate"))

        if kbps is None:

            # MKV files often have only the total bitrate.
            total = number(
                info.get("format", {}).get("bit_rate")
            )

            if total:

                audio = sum(
                    number(s.get("bit_rate")) or 0
                    for s in streams
                    if s.get("codec_type") == "audio"
                )

                kbps = total - audio if total > audio else None

        return {
            "width": number(video.get("width")),
            "height": number(video.get("height")),
            "fps": fps,
            "video_kbps": kbps / 1000 if kbps else None
        }

    @staticmethod
    def estimate_output_bytes(
        kept_seconds,
        crf,
        audio_streams,
        width=None,
        height=None,
        fps=None,
        source_video_kbps=None
    ):

        """
        Expected size of the exported file in bytes. It is an
        estimate: the real size depends on the picture.
        Video: pixels per second x bits per pixel for the CRF,
        not more than a part of the source video bitrate.
        Audio: AAC 320 kbit/s for each audio stream.
        Missing values: 1920 x 1080 at 25 fps.
        """

        if kept_seconds <= 0:
            return 0

        crf = int(crf)

        width = width or 1920
        height = height or 1080
        fps = fps or 25.0

        video_kbps = (
            width * height * fps
            * SIZE_BITS_PER_PIXEL.get(crf, 0.06)
            / 1000
        )

        if source_video_kbps:

            video_kbps = min(
                video_kbps,
                source_video_kbps
                * SIZE_SOURCE_CAP.get(crf, 0.95)
            )

        audio_kbps = EXPORT_AUDIO_KBPS * max(0, audio_streams)

        # About 1 % for the container (MKV / MP4).
        total_kbps = (video_kbps + audio_kbps) * 1.01

        return int(
            total_kbps * 1000 / 8 * kept_seconds
        )

    @staticmethod
    def format_size(size_bytes):

        """Short size text: "~850 MB" or "~2.4 GB"."""

        megabytes = size_bytes / (1024 * 1024)

        if megabytes >= 1024:
            return f"~{megabytes / 1024:.1f} GB"

        return f"~{max(1, round(megabytes))} MB"

    def update_size_estimate(self):

        """Show the expected size of the export (UI thread)."""

        if not hasattr(self, "size_estimate_var"):
            return

        if self.duration <= 0:

            self.size_estimate_var.set(
                "EXPECTED SIZE // --"
            )

            return

        kept = sum(
            end - start
            for start, end in self.calculate_kept_segments()
        )

        info = getattr(self, "video_info", None) or {}

        size = self.estimate_output_bytes(
            kept,
            self.get_crf(),
            len(self.audio_streams),
            info.get("width"),
            info.get("height"),
            info.get("fps"),
            info.get("video_kbps")
        )

        self.size_estimate_var.set(
            "EXPECTED SIZE // "
            f"{self.format_size(size)} (ESTIMATE)"
        )

    @staticmethod
    def is_mp4_family_output(path):

        """
        True when the output is MP4, MOV or M4V.

        These containers cannot store SubRip (srt) subtitles or
        font attachments. They need "mov_text" subtitles and no
        attachments. See Backlog B-02.
        """

        return os.path.splitext(
            path or ""
        )[1].lower() in (
            ".mp4",
            ".mov",
            ".m4v"
        )

    def calculate_kept_segments(self):

        cuts = self.normalize_cuts()

        kept = []

        cursor = 0.0

        for start, end in cuts:

            if start > cursor:

                kept.append(
                    (
                        cursor,
                        start
                    )
                )

            cursor = max(
                cursor,
                end
            )

        if cursor < self.duration:

            kept.append(
                (
                    cursor,
                    self.duration
                )
            )

        return kept

    def calculate_output_duration(self):

        return sum(
            end - start
            for start, end in self.calculate_kept_segments()
        )

    # ========================================================
    # FILTER COMPLEX
    # ========================================================

    def build_filter_complex(self):

        kept = (
            self.calculate_kept_segments()
        )

        if not kept:

            raise ValueError(
                "The cuts remove the entire video."
            )

        parts = []

        # ----------------------------------------------------
        # VIDEO
        # ----------------------------------------------------

        video_labels = []

        for index, (
            start,
            end
        ) in enumerate(kept):

            label = f"v{index}"

            parts.append(
                (
                    f"[0:v]"
                    f"trim=start={start:.6f}:"
                    f"end={end:.6f},"
                    f"setpts=PTS-STARTPTS"
                    f"[{label}]"
                )
            )

            video_labels.append(
                f"[{label}]"
            )

        parts.append(
            (
                "".join(video_labels)
                + f"concat=n={len(kept)}:"
                  "v=1:a=0[vout]"
            )
        )

        # ----------------------------------------------------
        # AUDIO
        # ----------------------------------------------------

        audio_labels = []

        for audio_index, stream in enumerate(
            self.audio_streams
        ):

            stream_index = stream["index"]

            labels = []

            for segment_index, (
                start,
                end
            ) in enumerate(kept):

                label = (
                    f"a{audio_index}_{segment_index}"
                )

                parts.append(
                    (
                        f"[0:{stream_index}]"
                        f"atrim=start={start:.6f}:"
                        f"end={end:.6f},"
                        f"asetpts=PTS-STARTPTS"
                        f"[{label}]"
                    )
                )

                labels.append(
                    f"[{label}]"
                )

            out_label = (
                f"aout{audio_index}"
            )

            parts.append(
                (
                    "".join(labels)
                    + f"concat=n={len(kept)}:"
                      "v=0:a=1"
                    f"[{out_label}]"
                )
            )

            audio_labels.append(
                out_label
            )

        return (
            ";".join(parts),
            audio_labels
        )

    # ========================================================
    # SUBTITLE PREPARATION
    # ========================================================

    def prepare_subtitles(
        self,
        temp_dir
    ):

        """
        Extract and retime every SubRip subtitle stream.

        Returns:

            [
                {
                    "path": retimed_srt_path,
                    "stream": original_stream
                }
            ]
        """

        if not self.subtitle_streams:
            return []

        ffmpeg = self.find_ffmpeg()

        if not ffmpeg:

            raise RuntimeError(
                "FFmpeg not found."
            )

        prepared = []

        for number, stream in enumerate(
            self.subtitle_streams
        ):

            codec = (
                stream.get(
                    "codec_name",
                    ""
                )
                .lower()
            )

            if codec != "subrip":

                self.ui_queue.put(
                    (
                        "status",
                        "Skipping unsupported subtitle "
                        f"format: {codec}"
                    )
                )

                continue

            original_path = os.path.join(
                temp_dir,
                f"subtitle_{number:03d}_original.srt"
            )

            retimed_path = os.path.join(
                temp_dir,
                f"subtitle_{number:03d}_retimed.srt"
            )

            self.ui_queue.put(
                (
                    "status",
                    f"Preparing subtitle "
                    f"{number + 1}/"
                    f"{len(self.subtitle_streams)}..."
                )
            )

            self.extract_subtitle(
                ffmpeg,
                stream,
                original_path
            )

            self.retime_srt(
                original_path,
                retimed_path
            )

            # A track with no text after the cuts gives an
            # empty .srt. FFmpeg cannot read it and stops the
            # whole export, so skip the track (B-44, ADR-018).
            if not self.srt_file_has_cues(
                retimed_path
            ):

                self.ui_queue.put(
                    (
                        "status",
                        f"Subtitle {number + 1} "
                        f"({self.stream_tag(stream, 'language') or 'und'}) "
                        "has no text after the cuts - skipped"
                    )
                )

                continue

            if os.path.isfile(
                retimed_path
            ):

                prepared.append(
                    {
                        "path": retimed_path,
                        "stream": stream
                    }
                )

        return prepared

    # ========================================================
    # EXTRACT SUBTITLE
    # ========================================================

    def extract_subtitle(
        self,
        ffmpeg,
        stream,
        output_path
    ):

        stream_index = stream["index"]

        command = [
            ffmpeg,

            "-hide_banner",
            "-loglevel",
            "error",

            "-i",
            self.input_file,

            "-map",
            f"0:{stream_index}",

            "-c:s",
            "srt",

            "-y",

            output_path
        ]

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            **self.subprocess_kwargs()
        )

        if result.returncode != 0:

            raise RuntimeError(
                "Could not extract subtitle stream.\n\n"
                + (
                    result.stderr.strip()
                    or "Unknown FFmpeg subtitle error."
                )
            )

        if not os.path.isfile(
            output_path
        ):

            raise RuntimeError(
                "FFmpeg did not create the temporary "
                "subtitle file."
            )

    # ========================================================
    # RETIME SRT
    # ========================================================

    def retime_srt(
        self,
        original_path,
        retimed_path
    ):

        kept = (
            self.calculate_kept_segments()
        )

        with open(
            original_path,
            "r",
            encoding="utf-8-sig",
            errors="replace"
        ) as file:

            text = file.read()

        blocks = text.replace(
            "\r\n",
            "\n"
        ).split(
            "\n\n"
        )

        output_blocks = []

        output_offset = 0.0

        for seg_start, seg_end in kept:

            for block in blocks:

                lines = block.splitlines()

                if len(lines) < 3:
                    continue

                time_line_index = None

                for i, line in enumerate(lines):

                    if "-->" in line:

                        time_line_index = i
                        break

                if time_line_index is None:
                    continue

                time_line = lines[
                    time_line_index
                ]

                try:

                    left, right = (
                        time_line.split(
                            "-->",
                            1
                        )
                    )

                    start = (
                        self.srt_time_to_seconds(
                            left.strip()
                        )
                    )

                    end = (
                        self.srt_time_to_seconds(
                            right.strip()
                        )
                    )

                except Exception:

                    continue

                overlap_start = max(
                    start,
                    seg_start
                )

                overlap_end = min(
                    end,
                    seg_end
                )

                if overlap_start >= overlap_end:
                    continue

                new_start = (
                    output_offset
                    + overlap_start
                    - seg_start
                )

                new_end = (
                    output_offset
                    + overlap_end
                    - seg_start
                )

                new_lines = list(
                    lines
                )

                new_lines[
                    time_line_index
                ] = (
                    self.seconds_to_srt_time(
                        new_start
                    )
                    + " --> "
                    + self.seconds_to_srt_time(
                        new_end
                    )
                )

                output_blocks.append(
                    "\n".join(
                        new_lines
                    )
                )

            output_offset += (
                seg_end - seg_start
            )

        with open(
            retimed_path,
            "w",
            encoding="utf-8"
        ) as file:

            for number, block in enumerate(
                output_blocks,
                1
            ):

                lines = block.splitlines()

                if not lines:
                    continue

                lines[0] = str(
                    number
                )

                file.write(
                    "\n".join(lines)
                )

                file.write(
                    "\n\n"
                )

    # ========================================================
    # SRT TIME
    # ========================================================

    @staticmethod
    def srt_time_to_seconds(value):

        value = value.strip().replace(
            ",",
            "."
        )

        hours, minutes, rest = (
            value.split(":")
        )

        seconds = float(rest)

        return (
            int(hours) * 3600
            + int(minutes) * 60
            + seconds
        )

    @staticmethod
    def seconds_to_srt_time(seconds):

        seconds = max(
            0,
            float(seconds)
        )

        hours = int(
            seconds // 3600
        )

        minutes = int(
            (seconds % 3600) // 60
        )

        whole_seconds = int(
            seconds % 60
        )

        milliseconds = int(
            round(
                (
                    seconds
                    - int(seconds)
                ) * 1000
            )
        )

        if milliseconds >= 1000:

            milliseconds = 0
            whole_seconds += 1

        if whole_seconds >= 60:

            whole_seconds = 0
            minutes += 1

        if minutes >= 60:

            minutes = 0
            hours += 1

        return (
            f"{hours:02d}:"
            f"{minutes:02d}:"
            f"{whole_seconds:02d},"
            f"{milliseconds:03d}"
        )

    # ========================================================
    # SUBTITLE TRACK METADATA (B-06)
    #
    # The retimed subtitles come from temporary .srt inputs.
    # These files have no language and no title, so FFmpeg
    # wrote every track as "und". These helpers give each
    # output subtitle track the values of its source stream.
    # ========================================================

    @staticmethod
    def stream_tag(stream, name):

        """Return a stream tag (any letter case), or ""."""

        tags = stream.get("tags") or {}

        for key, value in tags.items():

            if str(key).lower() == name.lower():
                return str(value).strip()

        return ""

    @staticmethod
    def subtitle_track_args(
        out_index,
        language,
        title,
        default=False,
        forced=False,
        hearing_impaired=False,
        mp4_family=False
    ):

        """FFmpeg output options for one subtitle track.

        out_index is the number of the track among the
        OUTPUT subtitle tracks (0, 1, 2 ...).
        """

        spec = f"s:s:{out_index}"

        language = (language or "").strip() or "und"

        args = [
            f"-metadata:{spec}",
            f"language={language}"
        ]

        title = (title or "").strip()

        if title:

            args.extend(
                [
                    f"-metadata:{spec}",
                    f"title={title}"
                ]
            )

            # MP4/MOV players (PotPlayer, VLC) show the
            # handler name. MKV has no handler name.
            if mp4_family:

                args.extend(
                    [
                        f"-metadata:{spec}",
                        f"handler_name={title}"
                    ]
                )

        flags = []

        if default:
            flags.append("default")

        if forced:
            flags.append("forced")

        if hearing_impaired:
            flags.append("hearing_impaired")

        args.extend(
            [
                f"-disposition:s:{out_index}",
                "+".join(flags) if flags else "0"
            ]
        )

        return args

    @classmethod
    def subtitle_metadata_args(cls, streams, mp4_family=False):

        """Output options for all retimed subtitle tracks.

        streams: the source streams, in the same order as the
        subtitle inputs of the export command.
        """

        args = []

        for out_index, stream in enumerate(streams):

            disposition = stream.get("disposition") or {}

            args.extend(
                cls.subtitle_track_args(
                    out_index,
                    cls.stream_tag(stream, "language"),
                    cls.stream_tag(stream, "title"),
                    default=bool(disposition.get("default")),
                    forced=bool(disposition.get("forced")),
                    hearing_impaired=bool(
                        disposition.get("hearing_impaired")
                    ),
                    mp4_family=mp4_family
                )
            )

        return args

    # ========================================================
    # CUT RECORD (B-41)
    #
    # The export stores its cut list in the output file
    # (global tag FAMILY_SAFE_CUTS) and in a sidecar file
    # "<output>.fscuts.json". ADD SUBTITLE reads it later to
    # retime an .srt made for the original video.
    # ========================================================

    @staticmethod
    def build_cut_record(cuts, duration, source_path):

        """Return the cut record of one export (a dict)."""

        return {
            "app": "Family-Safe-Cutter",
            "format": CUT_RECORD_FORMAT,
            "version": APP_VERSION,
            "source": os.path.basename(source_path or ""),
            "source_duration": round(float(duration), 6),
            "cuts": [
                [round(float(start), 6), round(float(end), 6)]
                for start, end in cuts
            ]
        }

    @staticmethod
    def cut_record_to_json(record):

        # ASCII only: the text goes into a file tag.
        return json.dumps(
            record,
            ensure_ascii=True,
            separators=(",", ":")
        )

    @staticmethod
    def parse_cut_record(text):

        """Return a valid cut record (dict), or None."""

        if not text:
            return None

        try:

            record = json.loads(text)

        except (TypeError, ValueError):

            return None

        if not isinstance(record, dict):
            return None

        if record.get("format") != CUT_RECORD_FORMAT:
            return None

        try:

            duration = float(record.get("source_duration"))

            cuts = [
                (float(start), float(end))
                for start, end in record.get("cuts")
            ]

        except (TypeError, ValueError):

            return None

        if duration <= 0:
            return None

        for start, end in cuts:

            if start < 0 or end <= start:
                return None

        record = dict(record)
        record["source_duration"] = duration
        record["cuts"] = cuts

        return record

    @staticmethod
    def sidecar_path(video_path):

        return video_path + CUT_RECORD_SIDECAR_SUFFIX

    @classmethod
    def cut_record_args(cls, record_json, mp4_family=False):

        """Output options that store the cut record as a tag."""

        if not record_json:
            return []

        args = [
            "-metadata",
            f"{CUT_RECORD_TAG}={record_json}"
        ]

        # Without this flag the MP4/MOV muxer drops tags
        # that it does not know.
        if mp4_family:

            args.extend(
                [
                    "-movflags",
                    "+use_metadata_tags"
                ]
            )

        return args

    @classmethod
    def find_cut_record(cls, format_tags, sidecar_text=None):

        """Find the cut record of an exported video.

        Look first in the file tags, then in the sidecar text.
        Return (record, "tag" | "sidecar"), or (None, None).
        """

        for key, value in (format_tags or {}).items():

            if str(key).upper() == CUT_RECORD_TAG:

                record = cls.parse_cut_record(value)

                if record:
                    return record, "tag"

        record = cls.parse_cut_record(sidecar_text)

        if record:
            return record, "sidecar"

        return None, None

    @classmethod
    def cut_timeline(cls, record):

        """A window-less object that has the cuts of a record.

        The protected retime_srt and calculate_kept_segments
        read only self.cuts and self.duration. With this object
        ADD SUBTITLE uses them without a change (ADR-001).
        """

        timeline = cls.__new__(cls)
        timeline.cuts = [tuple(cut) for cut in record["cuts"]]
        timeline.duration = float(record["source_duration"])

        return timeline

    def write_cut_sidecar(self, output_path, record_json):

        """Write "<output>.fscuts.json". Return an error or ""."""

        if not record_json:
            return ""

        try:

            with open(
                self.sidecar_path(output_path),
                "w",
                encoding="utf-8"
            ) as file:

                file.write(record_json)

        except OSError as exc:

            return str(exc)

        return ""

    # ========================================================
    # ADD SUBTITLE (B-41) - PURE HELPERS
    # ========================================================

    NO_CUT_RECORD_MESSAGE = (
        "This video has no stored cut list.\n\n"
        "Only videos exported by Family-Safe-Cutter 2.3 or "
        "later have it (inside the file, or in the file "
        "\"<video>.fscuts.json\" next to it).\n\n"
        "Without the cut list the app cannot move the "
        "subtitle times."
    )

    @staticmethod
    def decode_srt_bytes(data):

        """Decode the bytes of an .srt file.

        Return (text, encoding). Order: UTF-8 with BOM,
        UTF-16 with BOM, UTF-8, then Windows-1252 (cp1252).
        """

        if data.startswith(b"\xef\xbb\xbf"):

            return (
                data[3:].decode("utf-8", errors="replace"),
                "utf-8-sig"
            )

        if data.startswith((b"\xff\xfe", b"\xfe\xff")):

            return (
                data.decode("utf-16", errors="replace"),
                "utf-16"
            )

        try:

            return data.decode("utf-8"), "utf-8"

        except UnicodeDecodeError:

            return (
                data.decode("cp1252", errors="replace"),
                "cp1252"
            )

    @staticmethod
    def count_srt_cues(text):

        """Number of timing lines ("-->") in SRT text."""

        return sum(
            1
            for line in text.splitlines()
            if "-->" in line
        )

    @classmethod
    def srt_file_has_cues(cls, path):

        """True if the SRT file exists and has a timing line."""

        try:

            with open(
                path,
                "r",
                encoding="utf-8-sig",
                errors="replace"
            ) as file:

                return cls.count_srt_cues(file.read()) > 0

        except OSError:

            return False

    @staticmethod
    def normalize_language_code(text):

        """Return a 3-letter language code, or "" if invalid."""

        code = (text or "").strip().lower()

        if len(code) == 3 and code.isascii() and code.isalpha():
            return code

        return ""

    @staticmethod
    def default_add_subtitle_output(video_path):

        base, extension = os.path.splitext(video_path)

        return f"{base}-sub{extension}"

    @classmethod
    def add_subtitle_length_warning(cls, record, video_duration):

        """Text of a warning when the video length does not
        agree with the stored cut list. "" when it agrees.
        """

        if video_duration <= 0:
            return ""

        expected = cls.cut_timeline(
            record
        ).calculate_output_duration()

        if abs(expected - video_duration) <= (
            ADD_SUBTITLE_LENGTH_TOLERANCE
        ):
            return ""

        return (
            "The video is "
            f"{cls.format_duration_short(video_duration)} long, "
            "but its cut list gives "
            f"{cls.format_duration_short(expected)}. "
            "Maybe the video was changed after the export. "
            "Check the subtitle timing."
        )

    @classmethod
    def build_add_subtitle_command(
        cls,
        ffmpeg,
        video_path,
        srt_path,
        output_path,
        existing_subtitles,
        language,
        title,
        default=False,
        mp4_family=False
    ):

        """FFmpeg command that copies all streams of the video
        (no re-encode) and adds one subtitle track at the end.
        """

        new_index = existing_subtitles

        command = [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",

            # All inputs first.
            "-i",
            video_path,
            "-i",
            srt_path,

            "-map",
            "0",
            "-map",
            "1:0",

            "-c",
            "copy",

            f"-c:s:{new_index}",
            "mov_text" if mp4_family else "srt"
        ]

        # Only one track can be the default track.
        if default:

            for index in range(existing_subtitles):

                command.extend(
                    [
                        f"-disposition:s:{index}",
                        "-default"
                    ]
                )

        command.extend(
            cls.subtitle_track_args(
                new_index,
                language,
                title,
                default=default,
                mp4_family=mp4_family
            )
        )

        command.extend(
            [
                "-map_metadata",
                "0"
            ]
        )

        # Keep the FAMILY_SAFE_CUTS tag in MP4/MOV.
        if mp4_family:

            command.extend(
                [
                    "-movflags",
                    "+use_metadata_tags"
                ]
            )

        command.append(
            output_path
        )

        return command

    # ========================================================
    # ADD SUBTITLE (B-41) - PANEL
    # ========================================================

    def open_add_subtitle_panel(self):

        if (
            self.add_sub_window is not None
            and self.add_sub_window.winfo_exists()
        ):

            self.add_sub_window.deiconify()
            self.add_sub_window.lift()

            return

        window = tk.Toplevel(
            self.root
        )

        window.title(
            "ADD SUBTITLE"
        )

        window.configure(
            background=BG
        )

        window.transient(
            self.root
        )

        window.resizable(
            True,
            False
        )

        window.minsize(
            640,
            0
        )

        self.add_sub_window = window

        start_video = ""

        if (
            self.last_output_file
            and os.path.isfile(self.last_output_file)
        ):

            start_video = self.last_output_file

        self.add_sub_video_var = tk.StringVar(
            value=start_video
        )

        self.add_sub_srt_var = tk.StringVar()

        self.add_sub_language_var = tk.StringVar(
            value="eng"
        )

        self.add_sub_title_var = tk.StringVar(
            value="English (corrected)"
        )

        self.add_sub_default_var = tk.BooleanVar(
            value=True
        )

        self.add_sub_output_var = tk.StringVar(
            value=(
                self.default_add_subtitle_output(start_video)
                if start_video
                else ""
            )
        )

        self.add_sub_status_var = tk.StringVar(
            value="READY // CHOOSE A CUT VIDEO AND AN .SRT"
        )

        frame = ttk.Frame(
            window,
            padding=16
        )

        frame.pack(
            fill="both",
            expand=True
        )

        frame.columnconfigure(
            1,
            weight=1
        )

        ttk.Label(
            frame,
            text="ADD SUBTITLE",
            foreground=GREEN,
            font=("Cascadia Mono", 13, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="w"
        )

        ttk.Label(
            frame,
            text=(
                "Adds a corrected .srt, made for the ORIGINAL "
                "video, to a video that this app cut. The app "
                "moves the subtitle times to match the cuts. "
                "Video and audio are copied (no re-encode). "
                "The other tracks stay."
            ),
            style="Dim.TLabel",
            wraplength=600,
            justify="left"
        ).grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(4, 12)
        )

        def file_row(row, label, variable, command):

            ttk.Label(
                frame,
                text=label,
                foreground=TEXT_DIM,
                width=12
            ).grid(
                row=row,
                column=0,
                sticky="w",
                pady=4
            )

            ttk.Entry(
                frame,
                textvariable=variable
            ).grid(
                row=row,
                column=1,
                sticky="ew",
                pady=4
            )

            ttk.Button(
                frame,
                text="BROWSE",
                command=command
            ).grid(
                row=row,
                column=2,
                sticky="ew",
                padx=(10, 0),
                pady=4
            )

        file_row(
            2,
            "CUT VIDEO",
            self.add_sub_video_var,
            self.choose_add_subtitle_video
        )

        file_row(
            3,
            "SRT FILE",
            self.add_sub_srt_var,
            self.choose_add_subtitle_srt
        )

        track_row = ttk.Frame(
            frame
        )

        track_row.grid(
            row=4,
            column=0,
            columnspan=3,
            sticky="ew",
            pady=4
        )

        ttk.Label(
            track_row,
            text="LANGUAGE",
            foreground=TEXT_DIM,
            width=12
        ).pack(
            side="left"
        )

        ttk.Combobox(
            track_row,
            textvariable=self.add_sub_language_var,
            values=list(SUBTITLE_LANGUAGES),
            width=6
        ).pack(
            side="left"
        )

        ttk.Label(
            track_row,
            text="TRACK NAME",
            foreground=TEXT_DIM
        ).pack(
            side="left",
            padx=(16, 8)
        )

        ttk.Entry(
            track_row,
            textvariable=self.add_sub_title_var
        ).pack(
            side="left",
            fill="x",
            expand=True
        )

        ttk.Checkbutton(
            frame,
            text="MAKE THIS THE DEFAULT SUBTITLE TRACK",
            variable=self.add_sub_default_var
        ).grid(
            row=5,
            column=1,
            columnspan=2,
            sticky="w",
            pady=4
        )

        file_row(
            6,
            "SAVE AS",
            self.add_sub_output_var,
            self.choose_add_subtitle_output
        )

        ttk.Label(
            frame,
            textvariable=self.add_sub_status_var,
            foreground=GREEN_DIM,
            font=("Cascadia Mono", 9)
        ).grid(
            row=7,
            column=0,
            columnspan=3,
            sticky="w",
            pady=(12, 8)
        )

        buttons = ttk.Frame(
            frame
        )

        buttons.grid(
            row=8,
            column=0,
            columnspan=3,
            sticky="e"
        )

        ttk.Button(
            buttons,
            text="CLOSE",
            command=window.destroy
        ).pack(
            side="right",
            padx=(10, 0)
        )

        self.add_sub_button = ttk.Button(
            buttons,
            text=">> ADD SUBTITLE",
            command=self.start_add_subtitle,
            style="Export.TButton"
        )

        self.add_sub_button.pack(
            side="right"
        )

        if (
            self.add_sub_worker is not None
            and self.add_sub_worker.is_alive()
        ):

            self.add_sub_button.configure(
                state="disabled"
            )

    def choose_add_subtitle_video(self):

        path = filedialog.askopenfilename(
            parent=self.add_sub_window,
            title="Choose the video that this app cut",
            filetypes=[
                ("Video files", "*.mkv *.mp4 *.mov"),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        path = os.path.normpath(path)

        self.add_sub_video_var.set(path)

        self.add_sub_output_var.set(
            self.default_add_subtitle_output(path)
        )

    def choose_add_subtitle_srt(self):

        path = filedialog.askopenfilename(
            parent=self.add_sub_window,
            title="Choose the .srt for the ORIGINAL video",
            filetypes=[
                ("SubRip subtitles", "*.srt"),
                ("All files", "*.*")
            ]
        )

        if path:

            self.add_sub_srt_var.set(
                os.path.normpath(path)
            )

    def choose_add_subtitle_output(self):

        video = self.add_sub_video_var.get().strip()

        extension = os.path.splitext(video)[1] or ".mkv"

        current = self.add_sub_output_var.get().strip()

        path = filedialog.asksaveasfilename(
            parent=self.add_sub_window,
            title="Save the video with the new subtitle as",
            defaultextension=extension,
            initialdir=(
                os.path.dirname(current) if current else None
            ),
            initialfile=(
                os.path.basename(current) if current else None
            ),
            filetypes=[
                (extension.upper().lstrip(".") + " video",
                 "*" + extension)
            ]
        )

        if path:

            self.add_sub_output_var.set(
                os.path.normpath(path)
            )

    def start_add_subtitle(self):

        if (
            self.add_sub_worker is not None
            and self.add_sub_worker.is_alive()
        ):
            return

        parent = self.add_sub_window

        video = self.add_sub_video_var.get().strip().strip('"')
        srt = self.add_sub_srt_var.get().strip().strip('"')
        output = self.add_sub_output_var.get().strip().strip('"')

        language = self.normalize_language_code(
            self.add_sub_language_var.get()
        )

        problem = ""

        if not os.path.isfile(video):

            problem = "Choose the cut video (the file does not exist)."

        elif not os.path.isfile(srt):

            problem = "Choose the .srt file (the file does not exist)."

        elif not language:

            problem = (
                "LANGUAGE must be a 3-letter code, "
                "for example eng, ger or fre."
            )

        elif not output:

            problem = "Type a name in SAVE AS."

        elif (
            os.path.normcase(os.path.abspath(output))
            == os.path.normcase(os.path.abspath(video))
        ):

            problem = (
                "SAVE AS must be a new file. The app does not "
                "change the cut video itself."
            )

        elif (
            os.path.splitext(output)[1].lower()
            != os.path.splitext(video)[1].lower()
        ):

            problem = (
                "SAVE AS must have the same file type as the "
                f"video ({os.path.splitext(video)[1]})."
            )

        elif not os.path.isdir(
            os.path.dirname(os.path.abspath(output))
        ):

            problem = "The SAVE AS folder does not exist."

        if problem:

            messagebox.showerror(
                "ADD SUBTITLE",
                problem,
                parent=parent
            )

            return

        if os.path.exists(output):

            if not messagebox.askyesno(
                "OVERWRITE?",
                "The SAVE AS file already exists.\n\n"
                "Replace it?",
                parent=parent
            ):
                return

        job = {
            "video": video,
            "srt": srt,
            "output": output,
            "language": language,
            "title": self.add_sub_title_var.get().strip(),
            "default": bool(self.add_sub_default_var.get()),
            "mp4_family": self.is_mp4_family_output(output)
        }

        self.add_sub_button.configure(
            state="disabled"
        )

        self.add_sub_status_var.set(
            "WORKING..."
        )

        self.add_sub_worker = threading.Thread(
            target=self.add_subtitle_worker,
            args=(job,),
            daemon=True
        )

        self.add_sub_worker.start()

    # ========================================================
    # ADD SUBTITLE (B-41) - WORKER THREAD
    #
    # No Tk calls here. Messages go through self.ui_queue.
    # ========================================================

    def probe_file(self, ffprobe, path):

        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            **self.subprocess_kwargs()
        )

        if result.returncode != 0:

            raise RuntimeError(
                "Could not read the video.\n\n"
                + (result.stderr.strip() or "ffprobe failed.")
            )

        return json.loads(
            result.stdout
        )

    def run_ffmpeg_quiet(self, command, error_title):

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            **self.subprocess_kwargs()
        )

        if result.returncode != 0:

            lines = result.stderr.strip().splitlines()

            raise RuntimeError(
                f"{error_title}\n\n"
                + (
                    "\n".join(lines[-12:])
                    or f"FFmpeg exit code {result.returncode}."
                )
            )

    def add_subtitle_worker(self, job):

        def status(text):

            self.ui_queue.put(
                ("add_sub_status", text)
            )

        output = job["output"]
        temp_dir = None
        output_started = False

        try:

            ffmpeg = self.find_ffmpeg()
            ffprobe = self.find_ffprobe()

            if not ffmpeg or not ffprobe:

                raise RuntimeError(
                    "Both ffmpeg.exe and ffprobe.exe "
                    "are required."
                )

            # 1. Cut list: file tag first, then sidecar.
            status("READING THE CUT LIST...")

            info = self.probe_file(
                ffprobe,
                job["video"]
            )

            format_info = info.get("format", {})

            sidecar_text = None
            sidecar = self.sidecar_path(job["video"])

            if os.path.isfile(sidecar):

                with open(
                    sidecar,
                    "r",
                    encoding="utf-8-sig",
                    errors="replace"
                ) as file:

                    sidecar_text = file.read()

            record, origin = self.find_cut_record(
                format_info.get("tags"),
                sidecar_text
            )

            if not record:

                raise RuntimeError(
                    self.NO_CUT_RECORD_MESSAGE
                )

            try:

                video_duration = float(
                    format_info.get("duration") or 0
                )

            except ValueError:

                video_duration = 0.0

            warning = self.add_subtitle_length_warning(
                record,
                video_duration
            )

            existing_subtitles = sum(
                1
                for stream in info.get("streams", [])
                if stream.get("codec_type") == "subtitle"
            )

            temp_dir = tempfile.mkdtemp(
                prefix=".family_safe_addsub_",
                dir=os.path.dirname(os.path.abspath(output))
            )

            # 2. Read the .srt (any common encoding) and
            #    let FFmpeg clean it, as in the export.
            status("PREPARING THE SUBTITLE...")

            with open(job["srt"], "rb") as file:

                text, encoding = self.decode_srt_bytes(
                    file.read()
                )

            utf8_path = os.path.join(temp_dir, "input.srt")
            clean_path = os.path.join(temp_dir, "clean.srt")
            retimed_path = os.path.join(temp_dir, "retimed.srt")

            with open(
                utf8_path,
                "w",
                encoding="utf-8",
                newline=""
            ) as file:

                file.write(text)

            self.run_ffmpeg_quiet(
                [
                    ffmpeg,
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-y",
                    "-i",
                    utf8_path,
                    "-c:s",
                    "srt",
                    clean_path
                ],
                "FFmpeg could not read the .srt file."
            )

            # 3. Retime with the export code (not changed).
            self.cut_timeline(
                record
            ).retime_srt(
                clean_path,
                retimed_path
            )

            with open(
                retimed_path,
                "r",
                encoding="utf-8"
            ) as file:

                cues = self.count_srt_cues(
                    file.read()
                )

            if cues == 0:

                raise RuntimeError(
                    "No subtitle line is left after the cuts.\n\n"
                    "Is this .srt for the ORIGINAL (uncut) video?"
                )

            # 4. Copy all streams and add the new track.
            status(
                f"ADDING SUBTITLE TRACK ({cues} LINES)..."
            )

            command = self.build_add_subtitle_command(
                ffmpeg,
                job["video"],
                retimed_path,
                output,
                existing_subtitles,
                job["language"],
                job["title"],
                default=job["default"],
                mp4_family=job["mp4_family"]
            )

            output_started = True

            self.run_ffmpeg_quiet(
                command,
                "FFmpeg could not add the subtitle."
            )

            if not os.path.isfile(output):

                raise RuntimeError(
                    "FFmpeg completed but the new file "
                    "was not found."
                )

            # The new file gets the cut list too.
            self.write_cut_sidecar(
                output,
                self.cut_record_to_json(record)
            )

            self.ui_queue.put(
                (
                    "add_sub_done",
                    {
                        "output": output,
                        "cues": cues,
                        "encoding": encoding,
                        "origin": origin,
                        "warning": warning
                    }
                )
            )

        except Exception as exc:

            if output_started and os.path.isfile(output):

                try:

                    os.remove(output)

                except OSError:

                    pass

            self.ui_queue.put(
                ("add_sub_error", str(exc))
            )

        finally:

            if temp_dir:

                shutil.rmtree(
                    temp_dir,
                    ignore_errors=True
                )

    def on_add_subtitle_message(self, message_type, value):

        """UI thread: show a message of the ADD SUBTITLE worker."""

        panel_open = (
            self.add_sub_window is not None
            and self.add_sub_window.winfo_exists()
        )

        parent = self.add_sub_window if panel_open else self.root

        if message_type == "add_sub_status":

            if panel_open:
                self.add_sub_status_var.set(value)

            return

        if panel_open:

            self.add_sub_button.configure(
                state="normal"
            )

        if message_type == "add_sub_error":

            if panel_open:

                self.add_sub_status_var.set(
                    "ERROR // SUBTITLE NOT ADDED"
                )

            messagebox.showerror(
                "ADD SUBTITLE",
                value,
                parent=parent
            )

            return

        # add_sub_done
        self.last_output_file = value["output"]

        if panel_open:

            self.add_sub_status_var.set(
                "DONE // SUBTITLE TRACK ADDED"
            )

        output = value["output"]

        rows = [
            ("FILE", os.path.basename(output)),
            ("FOLDER", os.path.dirname(os.path.abspath(output))),
            ("SUBTITLE LINES", str(value["cues"])),
            ("SRT ENCODING", str(value["encoding"])),
            (
                "CUT LIST FROM",
                "the video file"
                if value["origin"] == "tag"
                else "the .fscuts.json file"
            ),
        ]

        if value["warning"]:
            rows.append(("WARNING", value["warning"]))

        self.show_done_window(
            "ADD SUBTITLE",
            "SUBTITLE TRACK ADDED",
            rows,
            output,
            parent=parent
        )

    # ========================================================
    # START EXPORT
    # ========================================================

    def start_export(self):

        if self.worker and self.worker.is_alive():
            return

        ffmpeg = self.find_ffmpeg()
        ffprobe = self.find_ffprobe()

        if not ffmpeg or not ffprobe:

            messagebox.showerror(
                "FFMPEG / FFPROBE",
                "Both ffmpeg.exe and ffprobe.exe "
                "are required."
            )

            return

        if not self.input_file:

            messagebox.showerror(
                "NO INPUT",
                "Select a video first."
            )

            return

        if not self.cuts:

            messagebox.showerror(
                "NO CUTS",
                "Add at least one cut."
            )

            return

        output_path, output_error = self.build_output_path(
            self.output_folder_var.get(),
            self.output_name_var.get()
        )

        if output_error:

            messagebox.showerror(
                "NO OUTPUT",
                output_error
            )

            return

        self.output_file = output_path

        if (
            os.path.abspath(
                self.input_file
            )
            ==
            os.path.abspath(
                self.output_file
            )
        ):

            messagebox.showerror(
                "INVALID OUTPUT",
                "Output must be different from "
                "the source."
            )

            return

        output_dir = os.path.dirname(
            os.path.abspath(
                self.output_file
            )
        )

        if not os.path.isdir(
            output_dir
        ):

            messagebox.showerror(
                "INVALID OUTPUT FOLDER",
                "The output folder does not exist."
            )

            return

        output_duration = (
            self.calculate_output_duration()
        )

        if output_duration <= 0.1:

            messagebox.showerror(
                "INVALID CUTS",
                "The cuts remove the entire video."
            )

            return

        if os.path.exists(
            self.output_file
        ):

            answer = messagebox.askyesno(
                "OVERWRITE?",
                "Output already exists.\n\n"
                "Replace it?"
            )

            if not answer:
                return

        self.cancel_requested = False

        self.last_ffmpeg_error = ""

        self.export_output_duration = (
            output_duration
        )

        # Cut record for the file tag and the sidecar (B-41).
        self.export_cut_json = self.cut_record_to_json(
            self.build_cut_record(
                self.normalize_cuts(),
                self.duration,
                self.input_file
            )
        )

        self.export_started_at = (
            time.monotonic()
        )

        # The checkbox value when the export starts.
        self.export_save_cut_list = bool(
            self.save_cut_list_var.get()
        )

        self.progress["value"] = 0

        self.export_info_var.set(
            (
                "EXPORT PREPARING // "
                f"OUTPUT DURATION "
                f"{self.format_duration_short(output_duration)}"
            )
        )

        self.set_export_button("cancel")

        # The player unloads the video during the export, so
        # FFmpeg gets its memory (B-27).
        self.unload_player_for_export()

        self.worker = threading.Thread(
            target=self.export_video,
            daemon=True
        )

        self.worker.start()

    # ========================================================
    # EXPORT IMPLEMENTATION
    # ========================================================

    def export_video(self):

        ffmpeg = self.find_ffmpeg()

        self.export_temp_dir = None

        subtitle_temp_files = []

        try:

            output_dir = os.path.dirname(
                os.path.abspath(
                    self.output_file
                )
            )

            # ------------------------------------------------
            # Temporary directory lives beside output.
            # This avoids weird path handling and keeps
            # temporary export data local to the job.
            # ------------------------------------------------

            temp_dir = tempfile.mkdtemp(
                prefix=".family_safe_v4_",
                dir=output_dir
            )

            self.export_temp_dir = temp_dir

            # ------------------------------------------------
            # Prepare subtitle files BEFORE constructing the
            # final FFmpeg command.
            # ------------------------------------------------

            subtitle_prepared = (
                self.prepare_subtitles(
                    temp_dir
                )
            )

            subtitle_temp_files = [
                item["path"]
                for item in subtitle_prepared
            ]

            (
                filter_complex,
                audio_labels
            ) = self.build_filter_complex()

            # ------------------------------------------------
            # IMPORTANT:
            #
            # ALL INPUTS MUST COME FIRST.
            #
            # FFmpeg requires:
            #
            # ffmpeg [input options] -i INPUT ...
            #        [more input options] -i INPUT2
            #        [output options] OUTPUT
            #
            # In the broken V4 code, -i subtitle.srt appeared
            # after output options such as -map.
            #
            # This version deliberately builds every -i first.
            # ------------------------------------------------

            command = [
                ffmpeg,

                "-hide_banner",

                "-y",

                "-progress",
                "pipe:1",

                "-nostats",

                "-i",
                self.input_file
            ]

            # ------------------------------------------------
            # SUBTITLE INPUTS
            # ------------------------------------------------

            for subtitle_file in subtitle_temp_files:

                command.extend(
                    [
                        "-i",
                        subtitle_file
                    ]
                )

            # ------------------------------------------------
            # FILTER COMPLEX
            # ------------------------------------------------

            command.extend(
                [
                    "-filter_complex",
                    filter_complex,

                    "-map",
                    "[vout]"
                ]
            )

            # ------------------------------------------------
            # AUDIO
            # ------------------------------------------------

            for label in audio_labels:

                command.extend(
                    [
                        "-map",
                        f"[{label}]"
                    ]
                )

            # ------------------------------------------------
            # SUBTITLES
            #
            # First media input = 0
            # Subtitle inputs = 1, 2, 3...
            # ------------------------------------------------

            for index in range(
                len(subtitle_temp_files)
            ):

                subtitle_input_index = (
                    1 + index
                )

                command.extend(
                    [
                        "-map",
                        f"{subtitle_input_index}:0"
                    ]
                )

            # ------------------------------------------------
            # ATTACHMENTS
            #
            # MP4/MOV cannot store attachments (fonts).
            # Mapping them makes the export fail (B-02).
            # ------------------------------------------------

            mp4_family_output = self.is_mp4_family_output(
                self.output_file
            )

            keep_attachments = (
                bool(self.attachment_streams)
                and not mp4_family_output
            )

            if self.attachment_streams and not keep_attachments:

                self.ui_queue.put(
                    (
                        "status",
                        "EXPORTING // FONTS SKIPPED "
                        "(MP4/MOV CANNOT STORE THEM)"
                    )
                )

            if keep_attachments:

                command.extend(
                    [
                        "-map",
                        "0:t?"
                    ]
                )

            # ------------------------------------------------
            # VIDEO
            # ------------------------------------------------

            command.extend(
                [
                    "-c:v",
                    "libx264",

                    "-preset",
                    "medium",

                    "-crf",
                    self.get_crf()
                ]
            )

            # ------------------------------------------------
            # AUDIO
            # ------------------------------------------------

            if audio_labels:

                command.extend(
                    [
                        "-c:a",
                        "aac",

                        "-b:a",
                        "320k"
                    ]
                )

            # ------------------------------------------------
            # SUBTITLES
            #
            # MP4/MOV need "mov_text". "srt" fails there (B-02).
            # ------------------------------------------------

            if subtitle_temp_files:

                command.extend(
                    [
                        "-c:s",
                        "mov_text" if mp4_family_output else "srt"
                    ]
                )

                # Language, title and default mark of each
                # source track (B-06, ADR-015).
                command.extend(
                    self.subtitle_metadata_args(
                        [
                            item["stream"]
                            for item in subtitle_prepared
                        ],
                        mp4_family_output
                    )
                )

            # ------------------------------------------------
            # ATTACHMENTS
            # ------------------------------------------------

            if keep_attachments:

                command.extend(
                    [
                        "-c:t",
                        "copy"
                    ]
                )

            # ------------------------------------------------
            # METADATA
            # ------------------------------------------------

            command.extend(
                [
                    "-map_metadata",
                    "0",

                    "-map_chapters",
                    "-1"
                ]
            )

            # Cut list as a file tag (B-41, ADR-016).
            command.extend(
                self.cut_record_args(
                    self.export_cut_json,
                    mp4_family_output
                )
            )

            command.append(
                self.output_file
            )

            self.ui_queue.put(
                (
                    "status",
                    "EXPORTING // ENCODING VIDEO..."
                )
            )

            # ------------------------------------------------
            # START PROCESS
            # ------------------------------------------------

            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                **self.subprocess_kwargs()
            )

            # ------------------------------------------------
            # STDERR READER
            # ------------------------------------------------

            stderr_thread = threading.Thread(
                target=self.read_stderr,
                daemon=True
            )

            stderr_thread.start()

            total_duration = (
                self.calculate_output_duration()
            )

            # ------------------------------------------------
            # PROGRESS LOOP
            # ------------------------------------------------

            while True:

                if self.cancel_requested:

                    self.terminate_process()

                    raise RuntimeError(
                        "Export cancelled."
                    )

                line = (
                    self.process.stdout.readline()
                )

                if not line:

                    if self.process.poll() is not None:
                        break

                    continue

                line = line.strip()

                if line.startswith(
                    "out_time_ms="
                ):

                    try:

                        value = int(
                            line.split(
                                "=",
                                1
                            )[1]
                        )

                        current = (
                            value / 1_000_000
                        )

                        if current < 0:
                            current = 0

                        if total_duration > 0:

                            percentage = min(
                                100,
                                (
                                    current
                                    / total_duration
                                ) * 100
                            )

                            elapsed = (
                                time.monotonic()
                                - self.export_started_at
                            )

                            remaining = (
                                self.estimate_remaining(
                                    percentage,
                                    elapsed
                                )
                            )

                            self.ui_queue.put(
                                (
                                    "progress",
                                    {
                                        "percentage":
                                            percentage,
                                        "elapsed":
                                            elapsed,
                                        "remaining":
                                            remaining
                                    }
                                )
                            )

                    except (
                        ValueError,
                        ZeroDivisionError
                    ):

                        pass

            return_code = (
                self.process.wait()
            )

            stderr_thread.join(
                timeout=1
            )

            if self.cancel_requested:

                raise RuntimeError(
                    "Export cancelled."
                )

            if return_code != 0:

                error_text = (
                    self.last_ffmpeg_error.strip()
                )

                if not error_text:

                    error_text = (
                        "FFmpeg returned exit code "
                        f"{return_code}."
                    )

                raise RuntimeError(
                    "FFmpeg failed.\n\n"
                    + error_text
                )

            if not os.path.isfile(
                self.output_file
            ):

                raise RuntimeError(
                    "FFmpeg completed but the output "
                    "file was not found."
                )

            self.ui_queue.put(
                (
                    "progress",
                    {
                        "percentage": 100.0,
                        "elapsed": (
                            time.monotonic()
                            - self.export_started_at
                        ),
                        "remaining": 0.0
                    }
                )
            )

            self.ui_queue.put(
                (
                    "success",
                    self.output_file
                )
            )

        except Exception as exc:

            # ------------------------------------------------
            # Delete incomplete output if FFmpeg failed.
            # ------------------------------------------------

            if (
                self.output_file
                and os.path.isfile(
                    self.output_file
                )
            ):

                try:

                    os.remove(
                        self.output_file
                    )

                except Exception:

                    pass

            self.ui_queue.put(
                (
                    "error",
                    str(exc)
                )
            )

        finally:

            self.process = None

            # ------------------------------------------------
            # Clean temporary export directory.
            # ------------------------------------------------

            if self.export_temp_dir:

                try:

                    shutil.rmtree(
                        self.export_temp_dir,
                        ignore_errors=True
                    )

                except Exception:

                    pass

                self.export_temp_dir = None

            self.ui_queue.put(
                (
                    "finished",
                    None
                )
            )

    # ========================================================
    # ESTIMATE
    # ========================================================

    @staticmethod
    def estimate_remaining(
        percentage,
        elapsed
    ):

        if percentage <= 0:
            return None

        if elapsed <= 0:
            return None

        fraction = (
            percentage / 100.0
        )

        total_estimated = (
            elapsed / fraction
        )

        remaining = (
            total_estimated - elapsed
        )

        if remaining < 0:
            remaining = 0

        return remaining

    # ========================================================
    # STDERR
    # ========================================================

    def read_stderr(self):

        process = self.process

        if not process:
            return

        try:

            lines = []

            for line in process.stderr:

                line = line.rstrip()

                if line:

                    lines.append(
                        line
                    )

            if lines:

                # Keep the final useful chunk rather than
                # flooding the GUI with FFmpeg's entire log.

                self.last_ffmpeg_error = "\n".join(
                    lines[-12:]
                )

        except Exception:

            pass

    # ========================================================
    # EXPORT BUTTON (EXPORT / CANCEL)
    # ========================================================

    @staticmethod
    def export_button_look(mode):

        """
        Text, ttk style and state of the export button.

        "no_media"   : gray EXPORT, disabled (no video loaded)
        "ready"      : green EXPORT
        "cancel"     : red CANCEL (the export runs)
        "cancelling" : red "STOPPING", disabled
        """

        if mode == "cancel":
            return CANCEL_BUTTON_TEXT, "Cancel.TButton", "normal"

        if mode == "cancelling":
            return CANCELLING_BUTTON_TEXT, "Cancel.TButton", "disabled"

        if mode == "ready":
            return EXPORT_BUTTON_TEXT, "Export.TButton", "normal"

        return EXPORT_BUTTON_TEXT, "Export.TButton", "disabled"

    def set_export_button(self, mode):

        text, style, state = self.export_button_look(mode)

        self.export_button_mode = mode

        self.export_button.configure(
            text=text,
            style=style,
            state=state
        )

    def export_button_clicked(self):

        mode = getattr(self, "export_button_mode", "no_media")

        if mode == "cancel":

            self.cancel_export()

        elif mode == "ready":

            self.start_export()

    # ========================================================
    # CANCEL
    # ========================================================

    def cancel_export(self):

        if not self.worker:
            return

        if not self.worker.is_alive():
            return

        answer = messagebox.askyesno(
            "CANCEL EXPORT",
            "Cancel the current export?"
        )

        # The export can end while the question is open.
        if answer and self.export_is_running():

            self.cancel_requested = True

            self.set_export_button("cancelling")

            self.status_var.set(
                "CANCELLING EXPORT..."
            )

            self.export_info_var.set(
                "STOPPING FFMPEG..."
            )

    def terminate_process(self):

        """
        Stop the running FFmpeg export and wait until it has exited.

        kill() always works on Windows, with or without a console.
        (The old CTRL_BREAK signal did not reach FFmpeg.) The wait
        makes Windows release the output file, so export_video can
        delete the cancelled file. See Backlog B-03.
        """

        process = self.process

        if not process:
            return

        if process.poll() is not None:
            return

        try:

            process.kill()

        except Exception:

            pass

        try:

            process.wait(
                timeout=5
            )

        except Exception:

            pass

    # ========================================================
    # QUEUE
    # ========================================================

    def poll_ui_queue(self):

        try:

            while True:

                message_type, value = (
                    self.ui_queue.get_nowait()
                )

                # --------------------------------------------
                # MEDIA LOADED
                # --------------------------------------------

                if message_type == "media_loaded":

                    duration = value[
                        "duration"
                    ]

                    self.duration_var.set(
                        "DURATION // "
                        + self.format_time(
                            duration
                        )
                    )

                    self.start_time = 0.0
                    self.end_time = duration

                    self.update_handle_labels()
                    self.draw_timeline()

                    self.stream_info_var.set(
                        (
                            f"VIDEO: 1    "
                            f"AUDIO: {value['audio']}    "
                            f"SUBTITLES: "
                            f"{value['subtitles']}    "
                            f"ATTACHMENTS: "
                            f"{value['attachments']}"
                        )
                    )

                    self.status_var.set(
                        "MEDIA LOADED // READY"
                    )

                    if not self.export_is_running():

                        self.set_export_button("ready")

                    self.update_size_estimate()

                    if self.player_ready:

                        self.hide_preview_message()

                # --------------------------------------------
                # PREVIEW
                # --------------------------------------------

                elif message_type == "preview":

                    self.show_preview(
                        value
                    )

                # --------------------------------------------
                # PROGRESS
                # --------------------------------------------

                elif message_type == "progress":

                    percentage = float(
                        value["percentage"]
                    )

                    elapsed = float(
                        value.get(
                            "elapsed",
                            0
                        )
                    )

                    remaining = value.get(
                        "remaining"
                    )

                    self.progress[
                        "value"
                    ] = percentage

                    if remaining is not None:

                        remaining_text = (
                            self.format_duration_short(
                                remaining
                            )
                        )

                        elapsed_text = (
                            self.format_duration_short(
                                elapsed
                            )
                        )

                        self.status_var.set(
                            (
                                "EXPORTING // "
                                f"{percentage:.1f}%"
                                " // "
                                f"ETA {remaining_text}"
                            )
                        )

                        self.export_info_var.set(
                            (
                                f"ELAPSED "
                                f"{elapsed_text}"
                                "    //    "
                                f"REMAINING "
                                f"{remaining_text}"
                            )
                        )

                    else:

                        self.status_var.set(
                            (
                                "EXPORTING // "
                                f"{percentage:.1f}%"
                            )
                        )

                # --------------------------------------------
                # STATUS
                # --------------------------------------------

                elif message_type == "status":

                    self.status_var.set(
                        value
                    )

                # --------------------------------------------
                # SUCCESS
                # --------------------------------------------

                elif message_type == "success":

                    self.progress[
                        "value"
                    ] = 100

                    self.status_var.set(
                        "EXPORT COMPLETE // FILE READY"
                    )

                    self.export_info_var.set(
                        "EXPORT COMPLETE // 100%"
                    )

                    self.last_output_file = value

                    # Sidecar cut list (B-41), only when the
                    # checkbox is on. A failure is not fatal:
                    # the file tag has the list too.
                    save_cut_list = getattr(
                        self, "export_save_cut_list", True
                    )

                    sidecar_error = ""

                    if save_cut_list:

                        sidecar_error = self.write_cut_sidecar(
                            value,
                            self.export_cut_json
                        )

                    if sidecar_error:

                        self.status_var.set(
                            "EXPORT COMPLETE // CUT LIST FILE "
                            "NOT WRITTEN"
                        )

                    # Read the new file in a worker thread, then
                    # show the "EXPORT COMPLETE" window
                    # ("export_report" message).
                    self.start_export_report(
                        value,
                        self.cut_list_note(
                            value,
                            save_cut_list,
                            sidecar_error
                        )
                    )

                elif message_type == "export_report":

                    self.show_done_window(
                        "EXPORT COMPLETE",
                        "FAMILY-SAFE VIDEO EXPORTED",
                        value["rows"],
                        value["path"]
                    )

                # --------------------------------------------
                # PLAYER (B-27)
                # --------------------------------------------

                elif message_type in (
                    "add_sub_status",
                    "add_sub_done",
                    "add_sub_error"
                ):

                    self.on_add_subtitle_message(
                        message_type,
                        value
                    )

                elif message_type == "player_ready":

                    self.on_player_ready()

                elif message_type == "player_state":

                    self.on_player_state(
                        value
                    )

                elif message_type == "player_error":

                    self.on_player_error(
                        value
                    )

                # --------------------------------------------
                # ERROR
                # --------------------------------------------

                elif message_type == "error":

                    self.status_var.set(
                        "ERROR // OPERATION FAILED"
                    )

                    self.export_info_var.set(
                        "EXPORT FAILED"
                    )

                    messagebox.showerror(
                        "ERROR",
                        value
                    )

                # --------------------------------------------
                # FINISHED
                # --------------------------------------------

                elif message_type == "finished":

                    self.set_export_button(
                        "ready" if self.duration > 0
                        else "no_media"
                    )

                    self.reload_player_after_export()

        except queue.Empty:

            pass

        self.root.after(
            30,
            self.poll_ui_queue
        )


# ============================================================
# MAIN
# ============================================================

def main():

    root = tk.Tk()

    app = FamilySafeCutter(
        root
    )

    def close():

        if (
            app.worker
            and app.worker.is_alive()
        ):

            answer = messagebox.askyesno(
                "EXPORT RUNNING",
                "An export is running.\n\n"
                "Cancel and exit?"
            )

            if not answer:
                return

            app.cancel_requested = True

            app.terminate_process()

        if app.preview_process:

            try:

                app.preview_process.kill()

            except Exception:

                pass

        app.stop_player()

        # The PNG preview folder (in AppData\Local\Temp).
        shutil.rmtree(
            os.path.dirname(app.preview_dir()),
            ignore_errors=True
        )

        root.destroy()

    root.protocol(
        "WM_DELETE_WINDOW",
        close
    )

    root.mainloop()


if __name__ == "__main__":
    main()
