"""Pilote Kuriimu2 (version ligne de commande) dans une vraie console Windows.

Kuriimu2 efface l'écran entre les commandes (Console.Clear) et plante si sa sortie est redirigée.
Ce script le lance dans une nouvelle console, tape les commandes au clavier (WriteConsoleInput)
et lit l'écran après chaque commande.

Usage : python -X utf8 travail/k2run.py "commande 1" "commande 2" ...
"""
import ctypes, ctypes.wintypes as wt, os, subprocess, sys, time

K2 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils', 'Kuriimu2', 'Kuriimu2.exe')
k32 = ctypes.WinDLL('kernel32', use_last_error=True)


class KEY_EVENT_RECORD(ctypes.Structure):
    _fields_ = [('bKeyDown', wt.BOOL), ('wRepeatCount', wt.WORD), ('wVirtualKeyCode', wt.WORD),
                ('wVirtualScanCode', wt.WORD), ('uChar', wt.WCHAR), ('dwControlKeyState', wt.DWORD)]


class INPUT_RECORD(ctypes.Structure):
    class _E(ctypes.Union):
        _fields_ = [('KeyEvent', KEY_EVENT_RECORD), ('pad', ctypes.c_byte * 16)]
    _fields_ = [('EventType', wt.WORD), ('Event', _E)]


class COORD(ctypes.Structure):
    _fields_ = [('X', wt.SHORT), ('Y', wt.SHORT)]


def type_line(h, text):
    recs = []
    for ch in text + '\r':
        for down in (1, 0):
            r = INPUT_RECORD(); r.EventType = 1
            k = r.Event.KeyEvent; k.bKeyDown = down; k.wRepeatCount = 1; k.uChar = ch
            k.wVirtualKeyCode = 0x0D if ch == '\r' else 0
            recs.append(r)
    arr = (INPUT_RECORD * len(recs))(*recs)
    n = wt.DWORD()
    k32.WriteConsoleInputW(h, arr, len(recs), ctypes.byref(n))


def screen(h, rows=60, cols=120):
    out = []
    buf = ctypes.create_unicode_buffer(cols)
    n = wt.DWORD()
    for y in range(rows):
        k32.ReadConsoleOutputCharacterW(h, buf, cols, COORD(0, y), ctypes.byref(n))
        out.append(buf.value[:n.value].rstrip())
    return '\n'.join(l for l in out if l)


def main(cmds, wait=4.0):
    env = dict(os.environ, DOTNET_ROLL_FORWARD='Major')
    p = subprocess.Popen([K2], cwd=os.path.dirname(K2), env=env,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
    time.sleep(3)
    k32.FreeConsole()
    for _ in range(20):
        if k32.AttachConsole(p.pid):
            break
        time.sleep(0.5)
    GENERIC_RW = 0xC0000000
    hin = k32.CreateFileW('CONIN$', GENERIC_RW, 3, None, 3, 0, None)
    hout = k32.CreateFileW('CONOUT$', GENERIC_RW, 3, None, 3, 0, None)
    log = []
    for c in cmds:
        type_line(hin, c)
        time.sleep(wait)
        log.append(f'>>> {c}\n{screen(hout)}')
    k32.FreeConsole()
    try:
        p.wait(10)
    except subprocess.TimeoutExpired:
        p.kill()
    res = '\n\n'.join(log)
    with open(os.path.join(os.environ.get('TEMP', '.'), 'k2run_log.txt'), 'w', encoding='utf-8') as f:
        f.write(res)


if __name__ == '__main__':
    main(sys.argv[1:])
