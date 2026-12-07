"""SHOBS-SCHED look: colors, fonts and the ttk styles (House Style shared with SHOBS-P).

Blue frame (sidebar and status bar) around a white centre; the three target-type colors (navy = Variable,
green = Transit, plum = Campaign) for blocks, tags and row tints; GREEN final-action buttons that dim briefly
when pressed; ✖ / ⚠ / ✔ status label styles.

High-DPI: fonts are given in points and paddings are multiplied by ui_scale(), so nothing is a fixed pixel width.
On Windows call enable_windows_dpi() BEFORE the Tk root exists; Tk then sets its own scaling from the monitor's
DPI (125–150 % on a 4K screen) and every point size follows."""
from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

if sys.platform == "win32":
    UI_FONT, MONO_FONT = "Segoe UI", "Consolas"
elif sys.platform == "darwin":
    UI_FONT, MONO_FONT = "Helvetica Neue", "Menlo"
else:
    UI_FONT, MONO_FONT = "DejaVu Sans", "DejaVu Sans Mono"

# ---- frame (SHOBS-P's Variables sidebar family) ---------------------------------------------------------------------
FRAME_BG = "#e7eef2"      # behind the white card
CARD = "#ffffff"
TEXT = "#1c2b33"
HINT = "#5d6d76"
SIDE = "#16324a"          # sidebar
STEP = "#1f4464"          # step buttons
STEP_ACTIVE = "#2a5a80"   # hover / current step
STEP_PRESSED = "#173651"  # a step button held down (darker than both)
STATUS_BG = "#10283b"     # status bar
SIDE_TEXT = "#f4f7f8"
SIDE_HINT = "#b7c7d1"
LINE = "#c9d6de"          # thin rules and borders

# ---- the three target types: navy = Variable, green = Transit, plum = Campaign (keys V / T / D) ----------------------
MODE_COLORS = {
    "V": {"name": "Variable", "dark": "#16324a", "light": "#2a5a80", "tint": "#e4edf4"},
    "T": {"name": "Transit", "dark": "#1d4a2f", "light": "#357a50", "tint": "#e3f1e7"},
    "D": {"name": "Campaign", "dark": "#4a1d47", "light": "#7a3576", "tint": "#f3e6f2"},
}

# ---- actions and status --------------------------------------------------------------------------------------------
GREEN = "#2e7d32"
GREEN_HOVER = "#256628"
BUTTON = "#e7eef2"         # a plain (secondary) button
BUTTON_OFF_BG = "#eceff1"  # a plain button that cannot be pressed now (gray, house rule 8)
BUTTON_OFF_FG = "#a3adb3"
BAD = "#b00020"           # ✖
WARN_FG = "#8a5a00"       # ⚠ (dark amber text on pale yellow: yellow text on white is unreadable)
WARN_BG = "#fff3c4"
OK = "#1f5f99"            # ✔ normal: blue text on white
VERDICT_GOOD = "#1b5e20"   # "Detectable": dark green text on pale green (1.4.0)
VERDICT_GOOD_BG = "#e3f3e4"
NOISE_COLORS = {"photon": "#1f5f99", "sky": "#7a8b95", "scint": "#e09a2d", "read": "#8e5aa8"}   # noise budget bar
BUSY_GREEN = "#4caf50"    # house rule 1 Nov 2026: same green as SHOBS-P's busy bar on the navy status strip
ICON = {"bad": "✖", "warn": "⚠", "ok": "✔"}

# ---- drawing (block bar, weather strip) ------------------------------------------------------------------------------
SKY_DAY = "#dce8f1"
SKY_CIVIL = "#a9bccd"
SKY_NAUTICAL = "#6d869c"
SKY_ASTRO = "#3e566c"
SKY_DARK = "#1b2a38"
MOON = "#e8c547"
MOON_FILL = "#fbf3d0"       # under the Moon altitude curve
MOON_TEXT = "#86680a"       # Moon label and degrees (dark gold: readable on white)
MERIDIAN = "#ffb74d"
LOCK = "#ffd54f"
CLOUD = "#9aa7b0"
TEMP = "#c0392b"
DEW = "#1f6fb2"
AIRMASS_LIGHT = "#e3f4f1"   # X = 1.0 (pale teal)
AIRMASS_DARK = "#00574b"    # X at or over the max-airmass setting (deep teal)
AIRMASS = "#00796b"         # the Airmass row: its label and numbers share the band's teal (John, 22 Oct)
CLOCK = "#1f5f99"           # the Site clock row: label, zone, ticks and hour numbers in one blue (John, 22 Oct)


def mode_color(mode: str, which: str = "light") -> str:
    return MODE_COLORS.get(mode or "V", MODE_COLORS["V"])[which]


def mix(c1: str, c2: str, f: float) -> str:
    """Blend two #rrggbb colors: f = 0 → c1, 1 → c2."""
    f = min(1.0, max(0.0, float(f)))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(a, b))


def airmass_color(x: float | None, max_airmass: float = 2.0) -> str:
    """Light at the zenith, darker as the airmass rises; full dark at the max-airmass setting."""
    if x is None or x != x:
        return AIRMASS_DARK
    top = max(1.05, float(max_airmass or 2.0))
    return mix(AIRMASS_LIGHT, AIRMASS_DARK, (float(x) - 1.0) / (top - 1.0))


def text_on(bg: str) -> str:
    """Black or white text, whichever reads better on bg."""
    r, g, b = (int(bg[i:i + 2], 16) for i in (1, 3, 5))
    return "#ffffff" if (0.299 * r + 0.587 * g + 0.114 * b) < 150 else TEXT


def enable_windows_dpi() -> None:
    """Per-monitor DPI awareness on Windows, so text is sharp at 125–150 % (call before tk.Tk())."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def ui_scale(widget) -> float:
    """The display's scaling against 96 dpi (at least 1.0), for pixel paddings and drawing sizes."""
    try:
        return max(float(widget.tk.call("tk", "scaling")) / 1.3333, 1.0)
    except Exception:
        return 1.0


def px(widget, n: float) -> int:
    return int(round(n * ui_scale(widget)))


def font(size: int = 10, *extra) -> tuple:
    return (UI_FONT, size, *extra)


def setup(root) -> ttk.Style:
    """Configure every ttk style the app uses."""
    from tkinter import font as tkfont
    st = ttk.Style(root)
    try:
        st.theme_use("clam")
    except Exception:
        pass
    s = lambda n: px(root, n)
    st.configure(".", font=font(10), background=FRAME_BG, foreground=TEXT)
    st.configure("TFrame", background=FRAME_BG)
    st.configure("Card.TFrame", background=CARD)
    st.configure("TLabel", background=FRAME_BG, foreground=TEXT)
    st.configure("Card.TLabel", background=CARD, foreground=TEXT)
    st.configure("Bold.TLabel", background=CARD, foreground=TEXT, font=font(10, "bold"))
    st.configure("Hint.TLabel", background=CARD, foreground=HINT)
    st.configure("Small.TLabel", background=CARD, foreground=HINT, font=font(9))
    st.configure("Title.TLabel", background=CARD, foreground=SIDE, font=font(16, "bold"))
    st.configure("Section.TLabel", background=CARD, foreground=SIDE, font=font(11, "bold"))
    # the small gray source tag beside a Setup field ("from SHOBS-P", "from FITS", "set here")
    st.configure("Tag.TLabel", background="#eceff1", foreground=HINT, font=font(8), padding=(s(4), 0))
    # ✖ / ⚠ / ✔ (color AND icon/word)
    st.configure("Bad.TLabel", background=CARD, foreground=BAD)
    st.configure("Warn.TLabel", background=WARN_BG, foreground=WARN_FG)
    st.configure("Ok.TLabel", background=CARD, foreground=OK)
    # the S/N verdict word (1.4.0): always the word with its colour; Out of reach is plain (not a ⚠)
    st.configure("VerdictGood.TLabel", background=VERDICT_GOOD_BG, foreground=VERDICT_GOOD, font=font(10, "bold"),
                 padding=(s(6), s(1)))
    st.configure("VerdictMarginal.TLabel", background=WARN_BG, foreground=WARN_FG, font=font(10, "bold"),
                 padding=(s(6), s(1)))
    st.configure("VerdictPlain.TLabel", background=CARD, foreground=TEXT, font=font(10, "bold"),
                 padding=(s(6), s(1)))
    # sidebar
    st.configure("Side.TFrame", background=SIDE)
    st.configure("Side.TLabel", background=SIDE, foreground=SIDE_TEXT)
    st.configure("SideTitle.TLabel", background=SIDE, foreground=SIDE_TEXT, font=font(13, "bold"))
    st.configure("SideHint.TLabel", background=SIDE, foreground=SIDE_HINT)
    st.configure("SideHead.TLabel", background=SIDE, foreground=SIDE_HINT, font=font(8, "bold"))
    st.configure("Step.TButton", anchor="w", padding=(s(12), s(8)), background=STEP, foreground=SIDE_TEXT,
                 borderwidth=0)
    # Fable X-13 (house rule 8): EVERY button darkens and looks pressed in when pressed (one helper, as SHOBS-P
    # and SHOBS-DATA), and a button that cannot be pressed looks gray
    st.map("Step.TButton", **button_map(STEP, STEP_ACTIVE, SIDE_TEXT, disabled_bg=STEP,
                                        disabled_fg=mix(STEP, SIDE_TEXT, 0.35)))
    st.configure("StepOn.TButton", anchor="w", padding=(s(12), s(8)), background=STEP_ACTIVE, foreground="#ffffff",
                 font=font(10, "bold"), borderwidth=0)
    st.map("StepOn.TButton", **button_map(STEP_ACTIVE, STEP_ACTIVE, "#ffffff"))
    # the same "on" look without the bold: for the long Credits and sources button, so it never widens the sidebar
    st.configure("StepOnPlain.TButton", anchor="w", padding=(s(12), s(8)), background=STEP_ACTIVE,
                 foreground="#ffffff", borderwidth=0)
    st.map("StepOnPlain.TButton", **button_map(STEP_ACTIVE, STEP_ACTIVE, "#ffffff"))
    for key, m in MODE_COLORS.items():
        st.configure(f"Mode{key}.TLabel", background=m["light"], foreground="#ffffff", font=font(9, "bold"),
                     padding=(s(8), s(2)))
    st.configure("Status.TFrame", background=STATUS_BG)
    st.configure("Status.TLabel", background=STATUS_BG, foreground="#d5e0e6")
    st.configure("StatusBad.TLabel", background=STATUS_BG, foreground="#ff8a80")
    st.configure("StatusWarn.TLabel", background=STATUS_BG, foreground="#ffd54f")
    st.configure("StatusOk.TLabel", background=STATUS_BG, foreground="#d5e0e6")
    # 1.4.1 (#5): the new-version note, a link on the navy strip (as SHOBS-FLUX's)
    st.configure("StatusLink.TLabel", background=STATUS_BG, foreground="#9fd3ff", font=font(10, "underline"))
    # final-action buttons: GREEN, darker and pressed in while pressed, gray when they cannot be pressed
    st.configure("Green.TButton", padding=(s(12), s(5)), background=GREEN, foreground="#ffffff",
                 font=font(10, "bold"), bordercolor=GREEN_HOVER, focuscolor="#ffffff")
    st.map("Green.TButton", **button_map(GREEN, GREEN_HOVER, "#ffffff", disabled_bg="#b9c9ba",
                                         disabled_fg="#eef3ee", disabled_border="#b9c9ba"))
    st.configure("TButton", padding=(s(10), s(4)), background=BUTTON, foreground=TEXT, bordercolor=LINE)
    st.map("TButton", **button_map(BUTTON, mix(BUTTON, "#000000", 0.06), TEXT, disabled_bg=BUTTON_OFF_BG,
                                   disabled_fg=BUTTON_OFF_FG, disabled_border=LINE))
    # forms and containers
    st.configure("TEntry", fieldbackground="#ffffff")
    st.configure("TCombobox", fieldbackground="#ffffff")
    st.configure("Card.TRadiobutton", background=CARD, foreground=TEXT)
    st.map("Card.TRadiobutton", background=[("active", "#f2f5f7")])
    st.configure("Card.TCheckbutton", background=CARD, foreground=TEXT)
    st.map("Card.TCheckbutton", background=[("active", "#f2f5f7")])
    st.configure("Group.TLabelframe", background=CARD, bordercolor=LINE)
    st.configure("Group.TLabelframe.Label", background=CARD, foreground=SIDE, font=font(10, "bold"))
    st.configure("TNotebook", background=CARD, bordercolor=LINE)
    st.configure("TNotebook.Tab", padding=(s(12), s(5)), font=font(10))
    st.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", SIDE)])
    # Fable X-14: the dialogs' busy bar is the house green too (one busy-bar look)
    st.configure("Card.Horizontal.TProgressbar", background=BUSY_GREEN, troughcolor="#e6edf2", bordercolor=LINE,
                 lightcolor=BUSY_GREEN, darkcolor=BUSY_GREEN)
    # the busy bar on the dark status strip
    st.configure("Status.Horizontal.TProgressbar", background=BUSY_GREEN,
                 troughcolor=mix(STATUS_BG, "#ffffff", 0.18), bordercolor=STATUS_BG, lightcolor=BUSY_GREEN,
                 darkcolor=BUSY_GREEN)
    # tables: rows tall enough for the font at any scaling (never clipped on high-DPI Windows)
    body = tkfont.Font(root, font=font(10))
    st.configure("Treeview", rowheight=int(body.metrics("linespace") * 1.55) + 2, font=font(10),
                 background="#ffffff", fieldbackground="#ffffff")
    st.configure("Treeview.Heading", font=font(10, "bold"), padding=(s(4), s(5)))
    st.map("Treeview", background=[("selected", "#cfe0ee")], foreground=[("selected", TEXT)])
    return st


def button_map(base: str, hover: str, fg: str, disabled_bg: str | None = None, disabled_fg: str | None = None,
               disabled_border: str | None = None) -> dict:
    """The ttk style.map options for a button whose normal color is `base` (the same helper as SHOBS-P's
    button_state_map and SHOBS-DATA's button_map; Fable X-13): disabled looks disabled (when colors are given),
    pressed is clearly darker than hover with a real inset, so every click shows at once. Order matters: disabled
    wins over pressed, pressed over hover."""
    pressed = mix(base, "#000000", 0.35)
    bg, fgs, border = [], [], [("pressed", mix(base, "#000000", 0.6))]
    if disabled_bg:
        bg.append(("disabled", disabled_bg))
    if disabled_fg:
        fgs.append(("disabled", disabled_fg))
    if disabled_border:
        border.insert(0, ("disabled", disabled_border))
    bg += [("pressed", pressed), ("active", hover)]
    fgs += [("pressed", fg), ("active", fg)]
    return {"background": bg, "foreground": fgs, "bordercolor": border,
            "lightcolor": [("pressed", mix(base, "#000000", 0.55))],
            "darkcolor": [("pressed", mix(base, "#ffffff", 0.25))]}


def green_button(parent, text: str, command, **kw) -> ttk.Button:
    """A final-action button (Build, Add, Copy, Print, Save…): green; darker while pressed (style map)."""
    return ttk.Button(parent, text=text, style="Green.TButton", command=command, **kw)


class HoverTip:
    """A small note shown while the pointer rests on a widget (after a short pause; gone when it leaves).
    `text` is words or a function giving them ("" = nothing to show). Used for the reason a button is gray."""

    DELAY_MS = 450

    def __init__(self, widget, text, log=None):
        self.widget, self.text = widget, text
        self.tip = None
        self.job = None
        self.log = log
        widget.bind("<Enter>", self._enter, add="+")
        widget.bind("<Leave>", self._leave, add="+")
        widget.bind("<ButtonPress>", self._leave, add="+")

    def words(self) -> str:
        try:
            return str((self.text() if callable(self.text) else self.text) or "")
        except Exception as exc:
            if self.log is not None:
                try:
                    self.log(f"hover note failed: {exc!r}")
                except Exception:
                    pass
            return ""

    def _enter(self, _e=None):
        self._cancel()
        try:
            self.job = self.widget.after(self.DELAY_MS, self._show)
        except tk.TclError:
            pass

    def _leave(self, _e=None):
        self._cancel()
        if self.tip is not None:
            try:
                self.tip.destroy()
            except tk.TclError:
                pass
            self.tip = None

    def _cancel(self):
        if self.job is not None:
            try:
                self.widget.after_cancel(self.job)
            except tk.TclError:
                pass
            self.job = None

    def _show(self):
        self.job = None
        text = self.words()
        if not text:
            return
        try:
            x = self.widget.winfo_rootx() + px(self.widget, 12)
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + px(self.widget, 4)
            self.tip = tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            tk.Label(tw, text=text, justify=tk.LEFT, background="#fffde7", foreground=TEXT, relief=tk.SOLID,
                     borderwidth=1, wraplength=px(self.widget, 360), font=font(9),
                     padx=px(self.widget, 6), pady=px(self.widget, 3)).pack()
        except tk.TclError:
            self.tip = None


class Gates:
    """Fable S-1 / D7 (house rules 7 and 8): a button that cannot work now is GRAY, with the reason on hover,
    instead of a live button that scolds after the click. add(widget, why): why() returns "" when the widget can
    work, else the reason in plain words. refresh() re-judges every gated widget; the app calls it on its own
    after every change (selection, tab, job start and end) and also every REFRESH_MS as a backstop, so a button is
    never left gray after the thing it waits for has happened."""

    REFRESH_MS = 300

    def __init__(self, root, log=None):
        self.root = root
        self.items: list[tuple] = []          # (widget, why, tip)
        self._job = None
        self.log = log                        # where a fault in a why-function is written (once per function)
        self._said: set = set()

    def add(self, widget, why, tip=None):
        ht = HoverTip(widget, lambda w=widget, f=why, t=tip: self.reason_of(f) or
                      ((t() if callable(t) else t) or ""), log=self.log)
        self.items.append((widget, why, ht))
        self._judge(widget, why)
        return widget

    def reason_of(self, why) -> str:
        """why()'s words. A fault in it (Fable review R1-14/R2-7: house rule 11) is written to the log once per
        function, never hidden; the button then stays as it is usable (a fault must not lock the user out)."""
        try:
            return str(why() or "")
        except Exception as exc:
            key = getattr(why, "__qualname__", repr(why))
            if key not in self._said and self.log is not None:
                self._said.add(key)
                try:
                    self.log(f"gray-button reason {key} failed: {exc!r}")
                except Exception:
                    pass
            return ""

    def reason(self, widget) -> str:
        for w, why, _t in self.items:
            if w is widget:
                return self.reason_of(why)
        return ""

    def _judge(self, widget, why):
        try:
            if not widget.winfo_exists():
                return False
            off = bool(self.reason_of(why))
            if off != widget.instate(["disabled"]):
                widget.state(["disabled"] if off else ["!disabled"])
            return True
        except tk.TclError:
            return False

    def refresh(self):
        self.items = [it for it in self.items if self._judge(it[0], it[1])]

    def start(self):
        def tick():
            self.refresh()
            try:
                self._job = self.root.after(self.REFRESH_MS, tick)
            except tk.TclError:
                self._job = None
        tick()


def status_style(kind: str) -> str:
    return {"bad": "Bad.TLabel", "warn": "Warn.TLabel", "ok": "Ok.TLabel"}.get(kind, "Card.TLabel")


def verdict_style(word: str) -> str:
    """The label style of an S/N verdict word: green for Detectable (and Detectable?), yellow for Marginal (and
    Marginal?), plain otherwise (Out of reach, Saturates)."""
    w = str(word or "")
    if w.startswith("Detectable"):
        return "VerdictGood.TLabel"
    if w.startswith("Marginal"):
        return "VerdictMarginal.TLabel"
    return "VerdictPlain.TLabel"


def kind_of(text: str) -> str:
    """'bad' / 'warn' / 'ok' from a message's leading icon."""
    t = (text or "").lstrip()
    if t.startswith(ICON["bad"]):
        return "bad"
    if t.startswith(ICON["warn"]):
        return "warn"
    return "ok"


def badge_image(root, mode: str, size: int | None = None) -> tk.PhotoImage:
    """A small square in the mode color (the Targets table's mode tag beside the name)."""
    from tkinter import font as tkfont
    if size is None:
        size = max(8, int(tkfont.Font(root, font=font(10)).metrics("linespace") * 0.7))
    img = tk.PhotoImage(master=root, width=size + 4, height=size)
    fill, edge = mode_color(mode, "light"), mode_color(mode, "dark")
    img.put(edge, to=(0, 0, size, size))
    img.put(fill, to=(1, 1, size - 1, size - 1))
    return img


# ---- the busy bar (House Style for every SHOBS app, John 26 Oct 2026) ----------------------------------------------
# ONE indicator for every delay: a back-and-forth (indeterminate) bar at the lower left of the window (the left end of
# the bottom status strip; a dialog has its own at the dialog's lower left) with words naming what it is doing.
# Multi-step jobs keep the same bar and change the words step by step; when the count is known the words carry it
# ("Finding suggested transits… 12 of 40"): it is never a filling bar. When the last job ends the bar goes away; the
# ✔ / ⚠ / ✖ result is shown where the job was started. The same class is meant to be copied into SHOBS-P unchanged.

class BusyBar(ttk.Frame):
    """The window's (or dialog's) busy bar. begin(words) → token; words(token, text) changes them; end(token) ends
    that job (idempotent). Several jobs at once: the newest one's words show; the bar goes when none is left."""

    SHOW_AFTER_MS = 250          # a job shorter than this never flashes the bar

    def __init__(self, parent, label_style: str = "Card.TLabel", frame_style: str = "Card.TFrame",
                 bar_style: str = "Card.Horizontal.TProgressbar"):
        super().__init__(parent, style=frame_style)
        # Fable X-15: a 1-px spacer that always stays packed. Tk keeps a frame at its last size when everything
        # packed in it goes away, so without it the status words beside the bar stayed pushed right after a job
        # (the same fix as SHOBS-FLUX and SHOBS-DATA)
        self._spacer = ttk.Frame(self, style=frame_style, width=1, height=1)
        self._spacer.pack(side=tk.LEFT)
        self.bar = ttk.Progressbar(self, mode="indeterminate", length=px(parent, 110), style=bar_style)
        self.var = tk.StringVar()
        self.label = ttk.Label(self, textvariable=self.var, style=label_style)
        self.jobs: dict[int, str] = {}           # token → words, oldest first
        self._next = 1
        self._show_job = None
        self.shown = False

    def begin(self, words: str) -> int:
        tok = self._next
        self._next += 1
        self.jobs[tok] = words
        self._refresh()
        return tok

    def words(self, tok: int, text: str) -> None:
        if tok in self.jobs:
            self.jobs[tok] = text
            self._refresh()

    def end(self, tok) -> None:
        if self.jobs.pop(tok, None) is not None:
            self._refresh()

    @property
    def text(self) -> str:
        """The words now showing ("" when idle); tests read this."""
        return list(self.jobs.values())[-1] if self.jobs else ""

    def _refresh(self) -> None:
        try:
            if self.jobs:
                self.var.set(self.text)
                if not self.shown and self._show_job is None:
                    self._show_job = self.after(self.SHOW_AFTER_MS, self._show)
            else:
                if self._show_job is not None:
                    self.after_cancel(self._show_job)
                    self._show_job = None
                self._hide()
        except tk.TclError:
            pass

    def _show(self) -> None:
        self._show_job = None
        if not self.jobs or self.shown:
            return
        try:
            self.bar.pack(side=tk.LEFT, padx=(0, px(self, 6)))
            self.label.pack(side=tk.LEFT, padx=(0, px(self, 12)))
            self.bar.start(15)
            self.shown = True
        except tk.TclError:
            pass

    def _hide(self) -> None:
        if not self.shown:
            return
        try:
            self.bar.stop()
            self.bar.pack_forget()
            self.label.pack_forget()
            self.var.set("")
        except tk.TclError:
            pass
        self.shown = False
