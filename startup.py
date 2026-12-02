# AI disclaimer: This file contains small sections of AI-generated code.
# isions made based off https://github.com/davidumoru/ascii-render
# Used to be mostly my code co pilot 
import importlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time


ROOT_DIR = Path(__file__).resolve().parent
VIDEO_PATH = ROOT_DIR / "Photos" / "rover_spin.mp4"
SCRIPT_DIRS = (ROOT_DIR / "Core", ROOT_DIR / "scripts")
IGNORED_DIRS = {
    ".tox",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "env",
    "node_modules",
    "site-packages",
    "venv",
}
RESET = "\033[0m"
RED = "\033[31m"
GRAY = "\033[90m"
BLACK_BG = "\033[40m"
ASCII_CHARS = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def colorize(text, color):
    if sys.stdout.isatty() and os.environ.get("TERM") != "dumb":
        return f"{BLACK_BG}{color}{text}{RESET}{BLACK_BG}"
    return text


def clear_screen():
    if sys.stdout.isatty():
        sys.stdout.write(f"{BLACK_BG}\033[2J\033[H")


def load_video_backend():
    try:
        return importlib.import_module("cv2")
    except ModuleNotFoundError as error:
        if error.name != "cv2":
            raise

        project_python = ROOT_DIR / ".venv" / "bin" / "python"
        if (
            project_python.is_file()
            and Path(sys.executable).resolve() != project_python.resolve()
        ):
            os.execv(
                str(project_python),
                [str(project_python), str(Path(__file__).resolve()), *sys.argv[1:]],
            )
        raise RuntimeError(
            f"OpenCV is required to play {VIDEO_PATH.name}; run startup.py "
            "with the project .venv Python interpreter."
        ) from error


def render_video_frame(cv2, frame, width, height, terminal_width):
    resized = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
    grayscale = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    padding = " " * max(0, (terminal_width - width) // 2)
    lines = []
    for y, row in enumerate(grayscale):
        line = []
        for x, pixel in enumerate(row):
            red, green, blue = (int(channel) for channel in rgb[y, x])
            char = ASCII_CHARS[int(pixel) * (len(ASCII_CHARS) - 1) // 255]
            line.append(f"\033[38;2;{red};{green};{blue}m{char}")
        lines.append(f"{padding}{''.join(line)}{RESET}{BLACK_BG}")
    return lines


def animate_video(stop_event, cv2, capture, width, height, terminal_width, delay):
    while not stop_event.is_set():
        frame_started = time.perf_counter()
        success, frame = capture.read()
        if not success:
            capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        lines = render_video_frame(cv2, frame, width, height, terminal_width)
        sys.stdout.write("\033[s\033[H")
        for line in lines:
            sys.stdout.write(f"\r{line}\033[K\n")
        sys.stdout.write("\033[u")
        sys.stdout.flush()
        stop_event.wait(max(0, delay - (time.perf_counter() - frame_started)))


def discover_scripts():
    scripts = set()
    for directory in SCRIPT_DIRS:
        if directory.is_dir():
            scripts.update(
                path.resolve()
                for path in directory.rglob("*.py")
                if path.name != "__init__.py"
                and not any(
                    part.startswith(".") or part in IGNORED_DIRS
                    for part in path.relative_to(directory).parts[:-1]
                )
            )
    return sorted(
        scripts,
        key=lambda path: path.relative_to(ROOT_DIR).as_posix().lower(),
    )


def launch_script(script_path):
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=ROOT_DIR,
            check=False,
        )
    except OSError as error:
        print(f"Could not launch {script_path.name}: {error}")
        return False
    if result.returncode != 0:
        print(f"{script_path.name} exited with status {result.returncode}.")
    return True


def print_script_grid(scripts):
    terminal_width = shutil.get_terminal_size((100, 40)).columns
    for index, script in enumerate(scripts, start=1):
        name = script.stem.replace("-", " ").replace("_", " ").title()
        print(f"{colorize(f'{index:>2}.', RED)}  {name}")
        if index % 5 == 0 and index < len(scripts):
            print(colorize("─" * terminal_width, GRAY))


def show_menu(cv2):
    terminal_width, terminal_height = shutil.get_terminal_size((100, 40))
    capture = cv2.VideoCapture(str(VIDEO_PATH))
    if not capture.isOpened():
        capture.release()
        raise RuntimeError(f"Could not open rover video: {VIDEO_PATH}")

    frame_width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if frame_width <= 0 or frame_height <= 0:
        capture.release()
        raise RuntimeError(f"Could not read rover video dimensions: {VIDEO_PATH}")

    max_video_height = max(1, terminal_height - 12)
    video_width = min(
        max(1, terminal_width - 1),
        max(1, int(max_video_height * 2 * frame_width / frame_height)),
    )
    video_height = min(
        max_video_height,
        max(1, int(frame_height / frame_width * video_width * 0.5)),
    )
    fps = capture.get(cv2.CAP_PROP_FPS)
    frame_delay = 1 / fps if fps > 0 else 1 / 30
    animation_stop = threading.Event()
    animation = None
    if sys.stdout.isatty() and os.environ.get("TERM") != "dumb":
        animation = threading.Thread(
            target=animate_video,
            args=(
                animation_stop,
                cv2,
                capture,
                video_width,
                video_height,
                terminal_width,
                frame_delay,
            ),
            daemon=True,
        )
        animation.start()

    try:
        while True:
            scripts = discover_scripts()
            clear_screen()
            if animation is not None:
                print("\n" * video_height, end="")
            print(colorize("DIRTLETS  |  Scripting Center", RED))
            print(colorize("─" * 42, GRAY))
            if not scripts:
                print(colorize("No Python scripts found.", GRAY))
            else:
                print_script_grid(scripts)

            print()
            print(colorize("Add .py files to Core/ or scripts/ to list them here.", GRAY))
            print(colorize("[R] Refresh     [Q] Quit", RED))
            try:
                choice = input(colorize("\nSelect a script: ", RED)).strip().lower()
            except EOFError:
                return

            if choice in {"q", "quit"}:
                return
            if choice in {"r", "refresh"}:
                continue
            if not choice.isdigit() or not 1 <= int(choice) <= len(scripts):
                print(colorize("Choose a listed number, R, or Q.", RED))
                input("Press Enter to continue...")
                continue

            launch_script(scripts[int(choice) - 1])
            input("\nPress Enter to return to the menu...")
    finally:
        if animation is not None:
            animation_stop.set()
            animation.join()
            sys.stdout.write(f"{RESET}\033[?25h\n")
            sys.stdout.flush()
        capture.release()


def main():
    if not sys.stdout.isatty() or os.environ.get("TERM") == "dumb":
        raise RuntimeError("The rover video menu requires an interactive terminal.")
    show_menu(load_video_backend())


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
