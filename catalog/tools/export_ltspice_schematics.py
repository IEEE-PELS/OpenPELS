from __future__ import annotations

import argparse
import ctypes
import shutil
import subprocess
import time
from pathlib import Path
from ctypes import wintypes

from PIL import ImageGrab


REPO = Path(__file__).resolve().parents[2]
LTSPICE_DIR = REPO / "library" / "ltspice" / "example"
TOOLS_DIR = REPO / "catalog" / "tools"
DEFAULT_LTSPICE_EXE = Path(r"C:\Users\minjiec\AppData\Local\Programs\ADI\LTspice\LTspice.exe")

WM_COMMAND = 0x0111
WM_CLOSE = 0x0010
SW_RESTORE = 9
CMD_VIEW_ZOOM_TO_FIT = 32883
CMD_TOOLS_COPY_BITMAP_TO_CLIPBOARD = 32800

user32 = ctypes.WinDLL("user32", use_last_error=True)


EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [EnumWindowsProc, wintypes.LPARAM]
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.restype = ctypes.c_int
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL


def window_title(hwnd: int) -> str:
    length = user32.GetWindowTextLengthW(hwnd)
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value


def visible_windows_for_pid(pid: int) -> list[tuple[int, str]]:
    windows: list[tuple[int, str]] = []

    @EnumWindowsProc
    def callback(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        window_pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(window_pid))
        if window_pid.value == pid:
            title = window_title(hwnd)
            if title:
                windows.append((hwnd, title))
        return True

    user32.EnumWindows(callback, 0)
    return windows


def wait_for_ltspice_window(pid: int, stem: str, timeout: float) -> int:
    deadline = time.time() + timeout
    target = stem.lower()
    last_titles: list[str] = []
    while time.time() < deadline:
        windows = visible_windows_for_pid(pid)
        last_titles = [title for _, title in windows]
        for hwnd, title in windows:
            lowered = title.lower()
            if "ltspice" in lowered and target in lowered:
                return hwnd
        time.sleep(0.25)
    raise TimeoutError(f"Timed out waiting for LTspice window for {stem}; saw {last_titles}")


def copy_schematic_bitmap(hwnd: int, delay: float) -> object:
    user32.ShowWindow(hwnd, SW_RESTORE)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.25)
    user32.PostMessageW(hwnd, WM_COMMAND, CMD_VIEW_ZOOM_TO_FIT, 0)
    time.sleep(0.35)
    user32.PostMessageW(hwnd, WM_COMMAND, CMD_TOOLS_COPY_BITMAP_TO_CLIPBOARD, 0)
    time.sleep(delay)
    image = ImageGrab.grabclipboard()
    if image is None:
        raise RuntimeError("LTspice did not place a bitmap image on the clipboard")
    return image


def export_one(ltspice_exe: Path, asc: Path, output: Path, timeout: float, clipboard_delay: float) -> None:
    proc = subprocess.Popen(
        [str(ltspice_exe), "-big", str(asc)],
        cwd=str(asc.parent),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    hwnd: int | None = None
    try:
        hwnd = wait_for_ltspice_window(proc.pid, asc.stem, timeout)
        image = copy_schematic_bitmap(hwnd, clipboard_delay)
        output.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGB").save(output)
        if output.stat().st_size <= 0:
            raise RuntimeError(f"Exported empty image: {output}")
    finally:
        if hwnd is not None:
            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def relative_export_path(asc: Path, root: Path) -> Path:
    return asc.with_suffix(".png").relative_to(root)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export LTspice schematics through Tools > Copy bitmap to Clipboard and replace source PNGs."
    )
    parser.add_argument("--ltspice", type=Path, default=DEFAULT_LTSPICE_EXE)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--clipboard-delay", type=float, default=1.0)
    parser.add_argument("--limit", type=int, default=0, help="Export only the first N schematics for testing.")
    parser.add_argument("--keep-temp", action="store_true")
    parser.add_argument("--no-replace", action="store_true", help="Export to the temp folder but do not replace source PNGs.")
    args = parser.parse_args()

    ltspice_exe = args.ltspice
    if not ltspice_exe.exists():
        raise FileNotFoundError(f"LTspice executable not found: {ltspice_exe}")

    schematics = sorted(LTSPICE_DIR.rglob("*.asc"))
    if args.limit:
        schematics = schematics[: args.limit]
    if not schematics:
        raise RuntimeError(f"No LTspice schematics found under {LTSPICE_DIR}")

    temp_dir = TOOLS_DIR / "_ltspice_gui_exports"
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    temp_dir.mkdir(parents=True)

    exported: list[tuple[Path, Path]] = []
    for index, asc in enumerate(schematics, start=1):
        temp_png = temp_dir / relative_export_path(asc, LTSPICE_DIR)
        print(f"[{index}/{len(schematics)}] {asc.relative_to(REPO)}")
        export_one(ltspice_exe, asc, temp_png, args.timeout, args.clipboard_delay)
        exported.append((asc.with_suffix(".png"), temp_png))

    if not args.no_replace:
        for destination, temp_png in exported:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(temp_png, destination)

    print(f"Exported {len(exported)} LTspice schematic PNG files.")
    if args.no_replace:
        print(f"Temporary exports kept at {temp_dir}")
    elif args.keep_temp:
        print(f"Temporary exports kept at {temp_dir}")
    else:
        shutil.rmtree(temp_dir)


if __name__ == "__main__":
    main()
