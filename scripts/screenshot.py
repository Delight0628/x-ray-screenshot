#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
X-Ray Screenshot — Windows 定向窗口精准截图工具
支持按进程名/标题/类名/HWND 指定窗口，X-Ray 透视模式截取被遮挡的窗口

GitHub: https://github.com/Delight0628/x-ray-screenshot
License: MIT
Version: 2.4.0
"""

import sys
import os
import ctypes
import glob
from ctypes import wintypes
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

try:
    from PIL import Image as PILImage, ImageGrab
except ImportError:
    print("Error: Pillow not installed. Run: pip install Pillow")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Windows API bindings (ctypes, no extra dependencies)
# ---------------------------------------------------------------------------

user32 = ctypes.windll.user32
gdi32  = ctypes.windll.gdi32

class RECT(ctypes.Structure):
    _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
    @property
    def width(self):  return self.right - self.left
    @property
    def height(self): return self.bottom - self.top

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)

# --- Window APIs ---
GetWindowTextLengthW = user32.GetWindowTextLengthW
GetWindowTextLengthW.argtypes = [wintypes.HWND]
GetWindowTextLengthW.restype = ctypes.c_int

GetWindowTextW = user32.GetWindowTextW
GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
GetWindowTextW.restype = ctypes.c_int

GetWindowRect = user32.GetWindowRect
GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
GetWindowRect.restype = ctypes.c_bool

IsWindowVisible = user32.IsWindowVisible
IsWindowVisible.argtypes = [wintypes.HWND]
IsWindowVisible.restype = ctypes.c_bool

IsIconic = user32.IsIconic
IsIconic.argtypes = [wintypes.HWND]
IsIconic.restype = ctypes.c_bool

GetClassNameW = user32.GetClassNameW
GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
GetClassNameW.restype = ctypes.c_int

GetWindowThreadProcessId = user32.GetWindowThreadProcessId
GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
GetWindowThreadProcessId.restype = wintypes.DWORD

ShowWindow = user32.ShowWindow
ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
ShowWindow.restype = ctypes.c_bool

SetProcessDpiAwareness = getattr(user32, 'SetProcessDpiAwareness', lambda *a: None)
SetProcessDPIAware     = getattr(user32, 'SetProcessDPIAware',     lambda: None)

OpenProcess = ctypes.windll.kernel32.OpenProcess
OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
OpenProcess.restype = wintypes.HANDLE

CloseHandle = ctypes.windll.kernel32.CloseHandle
CloseHandle.argtypes = [wintypes.HANDLE]
CloseHandle.restype = ctypes.c_bool

psapi = ctypes.windll.psapi
GetModuleFileNameExW = psapi.GetModuleFileNameExW
GetModuleFileNameExW.argtypes = [wintypes.HANDLE, wintypes.HMODULE, wintypes.LPWSTR, wintypes.DWORD]
GetModuleFileNameExW.restype = wintypes.DWORD

# --- GDI / PrintWindow for X-RAY ---
PrintWindow = user32.PrintWindow
PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
PrintWindow.restype = ctypes.c_bool

GetWindowDC = user32.GetWindowDC
GetWindowDC.argtypes = [wintypes.HWND]
GetWindowDC.restype = wintypes.HDC

CreateCompatibleDC = gdi32.CreateCompatibleDC
CreateCompatibleDC.argtypes = [wintypes.HDC]
CreateCompatibleDC.restype = wintypes.HDC

CreateCompatibleBitmap = gdi32.CreateCompatibleBitmap
CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
CreateCompatibleBitmap.restype = wintypes.HBITMAP

SelectObject = gdi32.SelectObject
SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
SelectObject.restype = wintypes.HGDIOBJ

DeleteObject = gdi32.DeleteObject
DeleteObject.argtypes = [wintypes.HGDIOBJ]
DeleteObject.restype = ctypes.c_bool

DeleteDC = gdi32.DeleteDC
DeleteDC.argtypes = [wintypes.HDC]
DeleteDC.restype = ctypes.c_bool

ReleaseDC = user32.ReleaseDC
ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
ReleaseDC.restype = ctypes.c_int

GetDIBits = gdi32.GetDIBits
GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, ctypes.c_uint, ctypes.c_uint,
                       ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
GetDIBits.restype = ctypes.c_int

# --- Constants ---
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
PW_RENDERFULLCONTENT = 2
SW_RESTORE   = 9
SW_MINIMIZE  = 6

# ---------------------------------------------------------------------------
# Configuration (no hardcoded paths — auto-detect at runtime)
# ---------------------------------------------------------------------------

MAX_SCREENSHOTS = 8


def get_default_output_dir():
    """Return the default output directory for screenshots.
    
    Priority:
    1. Current working directory (if writable)
    2. User's Desktop folder
    3. User's home directory
    """
    candidates = [
        os.getcwd(),
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.expanduser("~"),
    ]
    for d in candidates:
        if os.path.isdir(d) and os.access(d, os.W_OK):
            return d
    return "."  # fallback


OUTPUT_DIR = get_default_output_dir()
DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def get_process_name(pid):
    try:
        h = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h:
            return ""
        buf = ctypes.create_unicode_buffer(260)
        GetModuleFileNameExW(h, None, buf, 260)
        CloseHandle(h)
        name = buf.value
        return os.path.basename(name) if name else ""
    except Exception:
        return ""


def enum_windows():
    result = []
    def cb(hwnd, lp):
        if not IsWindowVisible(hwnd):
            return True
        n = GetWindowTextLengthW(hwnd)
        if n == 0:
            return True
        buf = ctypes.create_unicode_buffer(n + 1)
        GetWindowTextW(hwnd, buf, n + 1)
        title = buf.value.strip()
        if not title:
            return True
        cbuf = ctypes.create_unicode_buffer(256)
        GetClassNameW(hwnd, cbuf, 256)
        r = RECT()
        GetWindowRect(hwnd, ctypes.byref(r))
        pid = wintypes.DWORD()
        GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        pn = get_process_name(pid.value)
        if r.width > 0 and r.height > 0:
            result.append({
                'hwnd': hwnd,
                'title': title,
                'class_name': cbuf.value,
                'width': r.width,
                'height': r.height,
                'left': r.left,
                'top': r.top,
                'pid': pid.value,
                'process_name': pn,
                'minimized': bool(IsIconic(hwnd)),
            })
        return True

    user32.EnumWindows(WNDENUMPROC(cb), 0)
    result.sort(key=lambda w: -(w['width'] * w['height']))
    return result


def find_window(windows, target=None, process=None, win_class=None, hwnd=None,
                include_minimized=False):
    matches = []
    for w in windows:
        if w['minimized'] and not include_minimized:
            continue
        if hwnd is not None:
            if w['hwnd'] == hwnd:
                matches.append(w)
            continue
        score = 0
        if target:
            tl = target.lower()
            t2 = w['title'].lower()
            if tl == t2:
                score += 100
            elif tl in t2:
                score += 50
            else:
                mw = sum(1 for wd in tl.split() if wd in t2)
                if mw > 0:
                    score += mw * 10
        if process:
            pl = process.lower().replace('.exe', '')
            p2 = w['process_name'].lower().replace('.exe', '')
            if pl in p2 or p2 in pl:
                score += 80
            elif pl in p2:
                score += 60
        if win_class:
            cl = win_class.lower()
            c2 = w['class_name'].lower()
            if cl in c2:
                score += 70
        if score > 0:
            w['_score'] = score
            matches.append(w)

    matches.sort(key=lambda x: x.get('_score', 0), reverse=True)
    return matches


def screenshot_printwindow(hwnd, width, height):
    """X-Ray capture via PrintWindow API."""
    try:
        try:
            SetProcessDpiAwareness(2)
        except Exception:
            try:
                SetProcessDPIAware()
            except Exception:
                pass

        hdc = GetWindowDC(hwnd)
        mdc = CreateCompatibleDC(hdc)
        bmp = CreateCompatibleBitmap(hdc, width, height)
        SelectObject(mdc, bmp)

        ok = PrintWindow(hwnd, mdc, PW_RENDERFULLCONTENT)
        img = None
        if ok:
            class BIH(ctypes.Structure):
                _fields_ = [
                    ('biSize', ctypes.c_uint32), ('biWidth', ctypes.c_int),
                    ('biHeight', ctypes.c_int), ('biPlanes', ctypes.c_ushort),
                    ('biBitCount', ctypes.c_ushort), ('biCompression', ctypes.c_uint32),
                    ('biSizeImage', ctypes.c_uint32),
                    ('biXPelsPerMeter', ctypes.c_long),
                    ('biYPelsPerMeter', ctypes.c_long),
                    ('biClrUsed', ctypes.c_uint32),
                    ('biClrImportant', ctypes.c_uint32),
                ]
            class BMI(ctypes.Structure):
                _fields_ = [('bmiHeader', BIH)]
            bih = BIH()
            bih.biSize = ctypes.sizeof(BIH)
            bih.biWidth = width
            bih.biHeight = -height
            bih.biPlanes = 1
            bih.biBitCount = 32
            bih.biCompression = 0
            bmi = BMI()
            bmi.bmiHeader = bih
            buflen = width * height * 4
            buf = ctypes.create_string_buffer(buflen)
            GetDIBits(mdc, bmp, 0, height, buf, ctypes.byref(bmi), 0)
            img = PILImage.frombuffer('RGBA', (width, height), buf.raw, 'raw', 'BGRX', width * 4).convert('RGB')

        DeleteObject(bmp)
        DeleteDC(mdc)
        ReleaseDC(hdc, hdc)
        return img
    except Exception:
        try:
            DeleteObject(bmp)
            DeleteDC(mdc)
            ReleaseDC(hdc, hdc)
        except Exception:
            pass
        return None


def screenshot_window(win_info, method='auto'):
    """Capture window using the specified method (with auto fallback)."""
    hwnd = win_info['hwnd']
    left = win_info['left']
    top  = win_info['top']
    w    = win_info['width']
    h    = win_info['height']

    # Method 1: PrintWindow (X-Ray)
    if method in ('printwindow', 'auto'):
        img = screenshot_printwindow(hwnd, w, h)
        if img is not None:
            return img

    # Method 2: bbox crop (visible area only)
    if method in ('bbox', 'auto'):
        try:
            return ImageGrab.grab(bbox=(left, top, left + w, top + h))
        except Exception:
            pass

    # Method 3: fullscreen + crop (fallback)
    try:
        full = ImageGrab.grab()
        fw, fh = full.size
        cl = max(0, min(left, fw))
        ct = max(0, min(top, fh))
        cr = min(left + w, fw)
        cb = min(top + h, fh)
        if cr <= cl or cb <= ct:
            return full
        return full.crop((cl, ct, cr, cb))
    except Exception as e:
        raise RuntimeError(f"All capture methods failed: {e}")


def size_kb(fp):
    return os.path.getsize(fp) / 1024.0


def cleanup_old_screenshots(directory, pattern="screenshot_*.png", keep=MAX_SCREENSHOTS):
    """Delete oldest screenshots when count exceeds keep limit."""
    files = glob.glob(os.path.join(directory, pattern))
    if len(files) <= keep:
        return
    files.sort(key=os.path.getmtime)
    to_delete = files[:-keep]
    for f in to_delete:
        try:
            os.remove(f)
        except Exception:
            pass
    if to_delete:
        print(f"  [CLEANUP] Removed {len(to_delete)} old screenshot(s) (keep {keep})")


# ---------------------------------------------------------------------------
# CLI argument parser
# ---------------------------------------------------------------------------

def parse_args():
    args = {
        'mode': 'full',
        'target': None, 'process': None, 'win_class': None, 'hwnd': None,
        'workspace': False, 'output': None,
        'xray': False, 'method': 'auto',
    }
    i = 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a in ('--list', '-l'):
            args['mode'] = 'list'
        elif a in ('--title', '-t') and i + 1 < len(sys.argv):
            i += 1; args['mode'] = 'window'; args['target'] = sys.argv[i]
        elif a in ('--process', '-p') and i + 1 < len(sys.argv):
            i += 1; args['mode'] = 'window'; args['process'] = sys.argv[i]
        elif a in ('--class', '-c') and i + 1 < len(sys.argv):
            i += 1; args['mode'] = 'window'; args['win_class'] = sys.argv[i]
        elif a == '--hwnd' and i + 1 < len(sys.argv):
            i += 1; args['mode'] = 'window'; args['hwnd'] = int(sys.argv[i])
        elif a in ('--full', '-f'):
            args['mode'] = 'full'
        elif a in ('--workspace', '-w'):
            args['workspace'] = True
        elif a in ('--output', '-o') and i + 1 < len(sys.argv):
            i += 1; args['output'] = sys.argv[i]
        elif a in ('--xray', '-x'):
            args['xray'] = True; args['method'] = 'printwindow'
        elif a == '--method' and i + 1 < len(sys.argv):
            i += 1
            m = sys.argv[i].lower()
            args['method'] = m if m in ('printwindow', 'bbox', 'auto') else 'auto'
        i += 1
    return args


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main():
    args = parse_args()

    # --list mode: enumerate all visible windows
    if args['mode'] == 'list':
        wins = enum_windows()
        print(f"\n  Visible Windows ({len(wins)} total)\n")
        hdr = "  {:<4} {:<12} {:<8} {:<14} {:<26} {:<20} {}".format(
            "#", "HWND", "PID", "Size", "Class", "Process", "Title")
        print(hdr)
        print("  " + "-" * 115)
        for idx, w in enumerate(wins[:50], 1):
            flag = " *" if w['minimized'] else ""
            t = w['title']
            if len(t) > 45:
                t = t[:45] + "..."
            row = "  {:<4} {:<12} {:<8} {:5d}x{:<5d} {:<26} {:<20} {}{}".format(
                idx, str(w['hwnd']), str(w['pid']),
                w['width'], w['height'],
                w['class_name'], w['process_name'], t, flag)
            print(row)
        print("\n  * = minimized\n")
        print('  Usage:')
        print('    python screenshot.py --title "Edge"')
        print('    python screenshot.py --title "WeChat" --xray')
        print('    python screenshot.py --hwnd <HWND>')
        return

    # --full mode: fullscreen capture
    if args['mode'] == 'full':
        ss = ImageGrab.grab()
        if args.get('output'):
            fp = args['output']
        else:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            fp = os.path.join(OUTPUT_DIR, f"screenshot_full_{ts}.png")
        ss.save(fp, "PNG")
        cleanup_old_screenshots(OUTPUT_DIR, "screenshot_*.png", MAX_SCREENSHOTS)
        kb = size_kb(fp)
        fwd = fp.replace("\\", "/")
        print(f"[OK] Full-screen saved: {fwd} | {ss.width}x{ss.height} | {kb:.1f} KB")
        return

    # --window mode: target a specific window
    if args['mode'] == 'window':
        all_wins = enum_windows()
        matches = find_window(all_wins,
                              target=args.get('target'),
                              process=args.get('process'),
                              win_class=args.get('win_class'),
                              hwnd=args.get('hwnd'),
                              include_minimized=args.get('xray', False))

        if not matches:
            parts = []
            for k, lbl in [('target','title'),('process','process'),('win_class','class'),('hwnd','hwnd')]:
                v = args.get(k)
                if v:
                    parts.append(f"{lbl}={v}")
            crit = ", ".join(parts)
            print(f"[ERROR] No matching window found: {crit}")
            print("  Use --list to see available windows.")
            return

        tw = matches[0]
        if len(matches) > 1:
            print(f'[INFO] Found {len(matches)} matches, using: "{tw["title"][:50]}"')

        # X-RAY seamless mode: temp restore -> capture -> re-minimize
        was_min = tw['minimized']
        if was_min:
            ShowWindow(tw['hwnd'], SW_RESTORE)
            import time
            time.sleep(0.5)
            print("  (was minimized, temporarily restored for X-RAY capture)")

        tag = "X-RAY" if args.get('xray') else f"[{args['method']}]"
        print(f'\n[CAPTURE-{tag}] "{tw["title"][:60]}"')
        print(f"  HWND={tw['hwnd']} PID={tw['pid']} Size={tw['width']}x{tw['height']}")

        ss = screenshot_window(tw, method=args['method'])

        # Determine output path
        if args.get('output'):
            fp = args['output']
        else:
            safe_chars = "".join(c if c.isalnum() or c in '-_' else '_' for c in tw['title'][:30])
            safe_title = safe_chars.strip().replace(' ', '_')
            ts = datetime.now().strftime("%H%M%S")
            fn = f"screenshot_{safe_title}_{ts}.png"
            fp = os.path.join(OUTPUT_DIR, fn)

        ss.save(fp, "PNG")
        cleanup_old_screenshots(OUTPUT_DIR, "screenshot_*.png", MAX_SCREENSHOTS)
        kb = size_kb(fp)

        # Re-minimize if we restored it
        if was_min:
            ShowWindow(tw['hwnd'], SW_MINIMIZE)
            print("  (window restored to minimized state)")

        fwd = fp.replace("\\", "/")
        print(f'[OK] Saved: {fwd} | Window={tw["width"]}x{tw["height"]} Image={ss.width}x{ss.height} | {kb:.1f} KB')


if __name__ == '__main__':
    main()
