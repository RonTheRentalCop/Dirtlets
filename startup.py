# AI disclaimer: the menu, key handling and video renderer were rewritten with help
# from Claude (Anthropic, 2026). Video-to-ASCII idea based on
# https://github.com/davidumoru/ascii-render
"""Dirtlets scripting center.

A full-screen terminal menu beside a spinning ASCII render of the rover.
Arrow keys (or j/k) move, Enter runs, a number jumps to a script,
r refreshes the list, q or Esc quits.
"""
import importlib
import math
import os
import re
import select
import shutil
import signal
import subprocess
import sys
import termios
import time
import tty
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
VIDEO_PATH = ROOT_DIR / "Photos" / "rover_spin.mp4"
SCRIPT_DIRS = (ROOT_DIR / "Core", ROOT_DIR / "scripts")
IGNORED_DIRS = {
    ".tox", ".venv", "__pycache__", "build", "dist", "env",
    "node_modules", "site-packages", "venv",
}
ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
BOARD_IMPORTS = re.compile(r"^\s*(?:import|from)\s+(?:machine|network|espnow|micropython|utime)\b", re.M)

CSI = "\033["
RESET = CSI + "0m"
BG = CSI + "40m"
BOLD = CSI + "1m"


def fg(r, g, b):
    return f"{CSI}38;2;{r};{g};{b}m"


def bg(r, g, b):
    return f"{CSI}48;2;{r};{g};{b}m"


RED = fg(225, 38, 38)
RED_DIM = fg(120, 22, 22)
GRAY = fg(120, 120, 120)
GRAY_DIM = fg(70, 70, 70)
LIGHT = fg(205, 205, 205)
WHITE = fg(245, 245, 245)
SEL_BG = bg(72, 6, 6)

MENU_W = 46
INTRO_S = 1.1

GLYPHS = {
    "D": ("█▀▄", "█▄▀"), "I": ("█", "█"), "R": ("█▀█", "█▀▄"), "T": ("▀█▀", " █ "),
    "L": ("█  ", "█▄▄"), "E": ("█▀▀", "██▄"), "S": ("█▀", "▄█"),
}
BANNER = tuple(" ".join(GLYPHS[c][row] for c in "DIRTLETS") for row in (0, 1))


def goto(row, col):
    return f"{CSI}{row};{col}H"


def fit(text, width):
    return text[:width] if len(text) <= width else text[: max(0, width - 1)] + "…"


def ago(seconds):
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if seconds >= size:
            return f"{int(seconds // size)}{unit} ago"
    return "just now"


class Script:
    def __init__(self, path):
        self.path = path
        self.rel = path.relative_to(ROOT_DIR)
        self.name = path.stem.replace("-", " ").replace("_", " ").title()
        self.group = " › ".join(self.rel.parent.parts).upper()
        try:
            head = path.read_text(errors="ignore")[:4000]
        except OSError:
            head = ""
        self.board = bool(BOARD_IMPORTS.search(head))
        try:
            self.mtime = path.stat().st_mtime
        except OSError:
            self.mtime = time.time()


def discover_scripts():
    found = set()
    for directory in SCRIPT_DIRS:
        if directory.is_dir():
            found.update(
                path.resolve()
                for path in directory.rglob("*.py")
                if path.name != "__init__.py"
                and not any(
                    part.startswith(".") or part in IGNORED_DIRS
                    for part in path.relative_to(directory).parts[:-1]
                )
            )
    paths = sorted(found, key=lambda p: (p.parent.relative_to(ROOT_DIR).as_posix().lower(), p.name.lower()))
    return [Script(p) for p in paths]


def load_video_backend():
    """Import OpenCV, re-running under the project .venv if that's where it lives."""
    try:
        return importlib.import_module("cv2"), importlib.import_module("numpy")
    except ModuleNotFoundError as error:
        if error.name not in {"cv2", "numpy"}:
            raise
        project_python = ROOT_DIR / ".venv" / "bin" / "python"
        if project_python.is_file() and Path(sys.executable).resolve() != project_python.resolve():
            os.execv(str(project_python), [str(project_python), str(Path(__file__).resolve()), *sys.argv[1:]])
        return None, None


class RoverVideo:
    """Decodes the rover spin once per terminal size and keeps every frame as ready-made text."""

    def __init__(self, cv2, np, path):
        self.cv2, self.np = cv2, np
        self.cap = cv2.VideoCapture(str(path))
        if not self.cap.isOpened():
            raise RuntimeError(f"could not open {path.name}")
        self.count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if self.count <= 0:
            raise RuntimeError(f"could not read frames from {path.name}")
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.delay = 1 / fps if fps > 0 else 1 / 30
        self.pos = 0
        self.cache = {}
        self.size = None
        self._find_rover()

    def _read(self, index):
        if index != self.pos:
            self.cap.set(self.cv2.CAP_PROP_POS_FRAMES, index)
        ok, frame = self.cap.read()
        self.pos = index + 1
        return frame if ok else None

    def _find_rover(self):
        """Crop to the area the rover sweeps through, and remember the backdrop colour."""
        cv2, np = self.cv2, self.np
        box, shape = None, None
        for index in range(min(self.count, 150)):
            if index % 10:
                self.cap.grab()
                continue
            ok, frame = self.cap.read()
            if not ok:
                break
            shape = frame.shape
            small = frame[::4, ::4].astype(np.int16)
            self.backdrop = small[0, 0]
            ys, xs = np.nonzero(np.abs(small - self.backdrop).max(axis=2) > 20)
            if len(xs):
                b = (xs.min() * 4, ys.min() * 4, xs.max() * 4 + 4, ys.max() * 4 + 4)
                box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        self.pos = index + 1
        if box is None:
            raise RuntimeError("the rover video looks empty")
        h, w = shape[:2]
        pad = int(0.03 * max(box[2] - box[0], box[3] - box[1]))
        self.crop = (max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad))
        self.aspect = (self.crop[2] - self.crop[0]) / (self.crop[3] - self.crop[1])

    def frame(self, index, width, height):
        if self.size != (width, height):
            self.cache.clear()
            self.size = (width, height)
        lines = self.cache.get(index)
        if lines is None:
            frame = self._read(index)
            lines = self._render(frame, width, height) if frame is not None else [" " * width] * height
            self.cache[index] = lines
        return lines

    def _render(self, frame, width, height):
        cv2, np = self.cv2, self.np
        x0, y0, x1, y1 = self.crop
        crop = cv2.resize(frame[y0:y1, x0:x1], (width * 4, height * 4), interpolation=cv2.INTER_AREA)
        rover = (np.abs(crop.astype(np.int16) - self.backdrop).max(axis=2) > 20).astype(np.float32)
        cover = cv2.resize(rover, (width, height), interpolation=cv2.INTER_AREA)
        summed = cv2.resize(crop.astype(np.float32) * rover[..., None], (width, height), interpolation=cv2.INTER_AREA)
        on = cover > 0.45
        mask = on.tolist()
        rgb = (summed / np.maximum(cover, 1e-3)[..., None])[..., ::-1]
        lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        if on.any():
            lo, hi = np.percentile(lum[on], (3, 97))
        else:
            lo, hi = 0.0, 255.0
        shade = np.clip((lum - lo) / max(hi - lo, 1.0), 0, 1)
        chars = (10 + shade * (len(ASCII_CHARS) - 11)).astype(np.int32).tolist()
        grey = rgb.mean(axis=2, keepdims=True)
        rgb = grey + (rgb - grey) * 1.5
        peak = np.maximum(rgb.max(axis=2, keepdims=True), 1.0)
        rgb = rgb * ((95 + 0.62 * peak) / peak)
        colours = (np.clip(rgb, 0, 255) // 8 * 8).astype(np.int32).tolist()
        lines = []
        for y in range(height):
            parts, last = [], None
            row_mask, row_chars, row_cols = mask[y], chars[y], colours[y]
            for x in range(width):
                if not row_mask[x]:
                    parts.append(" ")
                    continue
                colour = row_cols[x]
                if colour != last:
                    parts.append(f"{CSI}38;2;{colour[0]};{colour[1]};{colour[2]}m")
                    last = colour
                parts.append(ASCII_CHARS[row_chars[x]])
            lines.append("".join(parts))
        return lines

    def close(self):
        self.cap.release()



class Terminal:
    def __init__(self):
        self.fd = sys.stdin.fileno()
        self.saved = termios.tcgetattr(self.fd)

    def enter(self):
        tty.setcbreak(self.fd)
        sys.stdout.write(f"\033[?1049h\033[?25l{BG}\033[2J")
        sys.stdout.flush()

    def leave(self):
        sys.stdout.write(f"{RESET}\033[2J\033[H\033[?25h\033[?1049l")
        sys.stdout.flush()
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.saved)

    def keys(self, timeout):
        ready, _, _ = select.select([self.fd], [], [], max(0.0, timeout))
        if not ready:
            return []
        data = os.read(self.fd, 64).decode(errors="ignore")
        names = {"\x1b[A": "up", "\x1b[B": "down", "\x1bOA": "up", "\x1bOB": "down",
                 "\x1b[H": "home", "\x1b[F": "end", "\x1b[5~": "pgup", "\x1b[6~": "pgdn"}
        out, i = [], 0
        while i < len(data):
            for seq, name in names.items():
                if data.startswith(seq, i):
                    out.append(name)
                    i += len(seq)
                    break
            else:
                out.append(data[i])
                i += 1
        return out


class App:
    def __init__(self, term, video, note=""):
        self.term = term
        self.video = video
        self.scripts = discover_scripts()
        self.sel = 0
        self.scroll = 0
        self.digits = ""
        self.digit_at = 0.0
        self.message = note
        self.message_at = time.monotonic() if note else 0.0
        self.index = 0
        self.started = time.monotonic()
        self.resized = True
        self.menu_dirty = True
        self.show_video = False

    def layout(self):
        cols, rows = os.get_terminal_size(sys.stdout.fileno())
        self.cols, self.rows = cols, rows
        self.show_video = False
        if self.video and cols >= MENU_W + 64 and rows >= 18:
            self.mx, self.my, self.mw, self.mh = cols - MENU_W, 2, MENU_W - 1, rows - 3
            area_w, area_h = self.mx - 5, rows - 3
            self._fit_video(area_w, area_h, 3, 2)
        elif self.video and cols >= 50 and rows >= 34:
            self.mw = min(cols - 4, 60)
            self.mh = min(rows // 2, len(self.scripts) + 14)
            self.mx, self.my = (cols - self.mw) // 2 + 1, rows - self.mh
            self._fit_video(cols - 4, self.my - 3, 3, 2)
        else:
            self.mw = min(cols - 4, 60)
            self.mx, self.my, self.mh = (cols - self.mw) // 2 + 1, 2, rows - 3
        self.resized = False
        self.menu_dirty = True
        return f"{BG}\033[2J"

    def _fit_video(self, area_w, area_h, x, y):
        aspect = self.video.aspect
        vw = min(area_w, int(area_h * 2 * aspect))
        vh = min(area_h, max(1, int(vw / aspect / 2)))
        if vw >= 24 and vh >= 8:
            self.vw, self.vh = vw, vh
            self.vx, self.vy = x + (area_w - vw) // 2, y + (area_h - vh) // 2
            self.show_video = True

    def draw(self, tick):
        now = time.monotonic()
        intro = min(1.0, (now - self.started) / INTRO_S)
        out = [self.layout()] if self.resized else []
        if self.show_video and tick:
            out.append(self.draw_video(intro))
        out.append(self.draw_banner(now, intro))
        if self.menu_dirty or intro < 1:
            out.append(self.draw_menu(intro))
            self.menu_dirty = False
        out.append(self.draw_status(now))
        sys.stdout.write("".join(out))
        sys.stdout.flush()

    def draw_video(self, intro):
        lines = self.video.frame(self.index, self.vw, self.vh)
        reveal = int(intro * (self.vh + 1))
        out = []
        for r, line in enumerate(lines):
            if intro < 1 and r > reveal:
                line = " " * self.vw
            elif intro < 1 and r == reveal:
                line = RED + "─" * self.vw
            out.append(f"{goto(self.vy + r, self.vx)}{BG}{line}")
        return "".join(out)

    def draw_banner(self, now, intro):
        shown = int(len(BANNER[0]) * min(1.0, intro * 1.6))
        out = []
        for row, text in enumerate(BANNER):
            parts = [goto(self.my + row, self.mx + 1), BG]
            for col, ch in enumerate(text):
                if col >= shown or ch == " ":
                    parts.append(" ")
                    continue
                s = 0.5 + 0.5 * math.sin(col * 0.28 - now * 3.2)
                parts.append(fg(int(150 + 105 * s), int(18 + 70 * s ** 6), int(18 + 70 * s ** 6)) + ch)
            out.append("".join(parts))
        return "".join(out)

    def menu_rows(self):
        rows, group = [], None
        for i, script in enumerate(self.scripts):
            if script.group != group:
                if group is not None:
                    rows.append(("gap", None))
                rows.append(("group", script.group))
                group = script.group
            rows.append(("item", i))
        return rows

    def draw_menu(self, intro):
        w, x = self.mw, self.mx
        lines = [
            GRAY + "S C R I P T I N G   C E N T E R",
            RED_DIM + "━" * w,
        ]
        list_h = max(1, self.mh - 3 - len(lines) - 5)
        rows = self.menu_rows()
        if self.scripts:
            sel_row = next(r for r, (kind, v) in enumerate(rows) if kind == "item" and v == self.sel)
            if sel_row < self.scroll + 1:
                self.scroll = max(0, sel_row - 1)
            elif sel_row >= self.scroll + list_h:
                self.scroll = sel_row - list_h + 1
            self.scroll = max(0, min(self.scroll, len(rows) - list_h))
        visible = rows[self.scroll: self.scroll + list_h]
        digits = len(str(len(self.scripts)))
        appear = max(0, int((intro - 0.35) / 0.65 * len(visible) * 1.5)) if intro < 1 else len(visible)
        for n, (kind, value) in enumerate(visible):
            if n >= appear:
                lines.append("")
            elif kind == "gap":
                lines.append("")
            elif kind == "group":
                lines.append(GRAY_DIM + " " + fit(value, w - 1))
            else:
                script = self.scripts[value]
                tag = "esp32" if script.board else ""
                name = fit(script.name, w - digits - 6 - len(tag) - 1)
                if value == self.sel:
                    body = f" {value + 1:>{digits}}  {name}"
                    pad = w - 1 - len(body) - len(tag)
                    lines.append(f"{SEL_BG}{RED}▌{WHITE}{BOLD}{body}{' ' * pad}{RESET}{SEL_BG}{RED}{tag}{RESET}{BG}")
                else:
                    body = f"{RED_DIM} {value + 1:>{digits}}  {LIGHT}{name}"
                    pad = w - 1 - (digits + 3 + len(name)) - len(tag)
                    lines.append(f" {body}{' ' * pad}{GRAY_DIM}{tag}")
        if not self.scripts:
            lines.append(GRAY + " No scripts yet: add .py files to Core/ or scripts/")
        lines += [""] * (2 + list_h - len(lines))
        if len(rows) > list_h:
            lines[-1] = GRAY_DIM + f" ↓ {len(rows) - list_h - self.scroll} more".ljust(w) if self.scroll + list_h < len(rows) else ""
            if self.scroll:
                lines[2] = GRAY_DIM + f" ↑ {self.scroll} more"

        lines.append(RED_DIM + "─" * w)
        if self.scripts:
            script = self.scripts[self.sel]
            lines.append(GRAY + fit(script.rel.as_posix(), w))
            detail = f"edited {ago(time.time() - script.mtime)}"
            if script.board and len(detail) + 24 <= w:
                lines.append(GRAY_DIM + detail + "  ·  " + RED + "runs on the ESP32")
            else:
                lines.append(GRAY_DIM + fit(detail, w))
        else:
            lines += ["", ""]
        lines.append("")
        lines.append(f"{RED}↑↓{GRAY} move  {RED}enter{GRAY} run  {RED}#{GRAY} jump  {RED}r{GRAY} refresh  {RED}q{GRAY} quit")

        start = self.my + 3
        return "".join(f"{goto(start + n, x)}{BG}{line}{RESET}{BG}\033[K" for n, line in enumerate(lines[: self.mh - 3]))

    def draw_status(self, now):
        if self.message and now - self.message_at > 4:
            self.message = ""
        left = f" {RED}●{GRAY} {len(self.scripts)} scripts"
        if self.show_video:
            left += f"{GRAY_DIM}   frame {self.index + 1:>3}/{self.video.count}"
        if self.digits:
            left += f"{GRAY_DIM}   go to {RED}{self.digits}_"
        right = f"{RED}{self.message}  " if self.message else f"{GRAY_DIM}{time.strftime('%H:%M:%S')}  "
        visible_right = len(re.sub(r"\033\[[0-9;]*m", "", right))
        return f"{goto(self.rows, 1)}{BG}{left}\033[K{goto(self.rows, max(1, self.cols - visible_right))}{right}"

    def handle(self, key):
        """Returns "quit", "run" or None."""
        count = len(self.scripts)
        if self.started + INTRO_S > time.monotonic():
            self.started = time.monotonic() - INTRO_S
        if key in ("q", "Q", "\x1b", "\x03", "\x04"):
            return "quit"
        if key in ("r", "R"):
            current = self.scripts[self.sel].path if count else None
            self.scripts = discover_scripts()
            paths = [s.path for s in self.scripts]
            self.sel = paths.index(current) if current in paths else 0
            self.message = f"found {len(self.scripts)} scripts"
            self.message_at = time.monotonic()
            self.resized = True
            return None
        if not count:
            return None
        if key in ("up", "k", "K"):
            self.sel = (self.sel - 1) % count
        elif key in ("down", "j", "J", "\t"):
            self.sel = (self.sel + 1) % count
        elif key in ("home", "g"):
            self.sel = 0
        elif key in ("end", "G"):
            self.sel = count - 1
        elif key == "pgup":
            self.sel = max(0, self.sel - 8)
        elif key == "pgdn":
            self.sel = min(count - 1, self.sel + 8)
        elif key in ("\r", "\n", " "):
            self.digits = ""
            return "run"
        elif key.isdigit():
            if time.monotonic() - self.digit_at > 1.2:
                self.digits = ""
            self.digits += key
            self.digit_at = time.monotonic()
            number = int(self.digits)
            if 1 <= number <= count:
                self.sel = number - 1
            if len(self.digits) >= len(str(count)) or number * 10 > count:
                self.digits = ""
        self.menu_dirty = True
        return None

    def run_selected(self):
        script = self.scripts[self.sel]
        self.term.leave()
        width = shutil.get_terminal_size((80, 24)).columns
        print(f"{RED}{'━' * width}{RESET}")
        print(f"{RED}▶{RESET} {BOLD}{script.name}{RESET}  {GRAY}{script.rel.as_posix()}{RESET}")
        if script.board:
            print(f"{GRAY}  This imports MicroPython modules, so it may only work on the ESP32.{RESET}")
        print(f"{RED_DIM}{'─' * width}{RESET}", flush=True)
        started = time.monotonic()
        try:
            proc = subprocess.Popen([sys.executable, str(script.path)], cwd=ROOT_DIR)
        except OSError as error:
            status = f"{RED}could not start: {error}{RESET}"
        else:
            while True:
                try:
                    code = proc.wait()
                    break
                except KeyboardInterrupt:
                    continue
            took = time.monotonic() - started
            status = (f"{GRAY}finished in {took:.1f}s{RESET}" if code == 0
                      else f"{RED}exited with status {code}{RESET} {GRAY}after {took:.1f}s{RESET}")
        print(f"\n{RED_DIM}{'─' * width}{RESET}")
        print(f"{status}   {GRAY}press any key to return to the menu{RESET}", flush=True)
        tty.setcbreak(self.term.fd)
        termios.tcflush(self.term.fd, termios.TCIFLUSH)
        os.read(self.term.fd, 64)
        self.term.enter()
        self.resized = True

    def loop(self):
        delay = self.video.delay if self.video else 1 / 20
        next_tick = time.monotonic()
        while True:
            now = time.monotonic()
            tick = now >= next_tick
            if tick:
                if self.show_video:
                    self.index = (self.index + 1) % self.video.count
                next_tick = max(next_tick + delay, now)
            self.draw(tick or self.resized)
            for key in self.term.keys(next_tick - time.monotonic()):
                action = self.handle(key)
                if action == "quit":
                    return
                if action == "run":
                    self.run_selected()
                    next_tick = time.monotonic()
                    break


def plain_menu():
    """Fallback when there's no interactive terminal."""
    scripts = discover_scripts()
    for i, script in enumerate(scripts, start=1):
        print(f"{i:>2}. {script.rel.as_posix()}")
    choice = input("Select a script (or q): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(scripts):
        subprocess.run([sys.executable, str(scripts[int(choice) - 1].path)], cwd=ROOT_DIR, check=False)


def main():
    if not (sys.stdin.isatty() and sys.stdout.isatty()) or os.environ.get("TERM") == "dumb":
        plain_menu()
        return

    video, note = None, ""
    cv2, np = load_video_backend()
    if cv2 is None:
        note = "OpenCV not found, video off"
    elif not VIDEO_PATH.is_file():
        note = f"{VIDEO_PATH.name} missing, video off"
    else:
        try:
            video = RoverVideo(cv2, np, VIDEO_PATH)
        except RuntimeError as error:
            note = f"video off: {error}"

    term = Terminal()
    app = App(term, video, note)
    signal.signal(signal.SIGWINCH, lambda *_: setattr(app, "resized", True))
    term.enter()
    try:
        app.loop()
    except KeyboardInterrupt:
        pass
    finally:
        term.leave()
        if video:
            video.close()


if __name__ == "__main__":
    main()
