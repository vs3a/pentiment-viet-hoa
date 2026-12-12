# -*- coding: utf-8 -*-
"""Bộ cài Việt hóa Pentiment.
- Cài: sao lưu file gốc, vá font (ghép chữ Việt từ chính font game + font dự phòng EB Garamond),
  thêm ngôn ngữ "Tiếng Việt" và bản dịch.
- Gỡ: khôi phục file gốc, xóa ngôn ngữ đã thêm.
Không phân phối file game: mọi thay đổi được tạo trên máy người dùng từ file gốc của họ."""
import os, sys, json, re, shutil, struct, copy, threading, traceback

APP = 'Pentiment Việt hóa'
VERSION = '1.0'
BACKUP = 'VietHoa_backup'
LATIN = ['MO_Cursive', 'MO_Druckeryn', 'MO_Peasant', 'MO_Textura', 'MO_Threadpuller']
FALLBACK = 'LiberationSans SDF - Fallback'
GUID_RE = re.compile(rb'\x20\x00\x00\x00[0-9a-f]{32}\x00')
LANG_XML = '''<?xml version="1.0" encoding="utf-8"?>
<Language>
  <Name>vietnamese</Name>
  <Folder>vivn</Folder>
  <SteamAPICode>vietnamese</SteamAPICode>
  <GUIString>Tiếng Việt</GUIString>
</Language>
'''


def res(*p):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *p)


# ---------------------------------------------------------------- tìm game
def _steam_libraries():
    """Đọc thư mục Steam từ registry + libraryfolders.vdf."""
    roots = []
    try:
        import winreg
        for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                          (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
            try:
                with winreg.OpenKey(hive, key) as k:
                    for val in ('SteamPath', 'InstallPath'):
                        try:
                            roots.append(winreg.QueryValueEx(k, val)[0].replace('/', '\\'))
                        except OSError:
                            pass
            except OSError:
                pass
    except ImportError:
        pass
    libs = set(roots)
    for r in roots:
        vdf = os.path.join(r, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(vdf):
            for m in re.finditer(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='ignore').read()):
                libs.add(m.group(1).replace('\\\\', '\\'))
    return [os.path.join(l, 'steamapps', 'common', 'Pentiment') for l in libs]


def _gog_paths():
    out = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\GOG.com\Games') as k:
            for i in range(winreg.QueryInfoKey(k)[0]):
                try:
                    with winreg.OpenKey(k, winreg.EnumKey(k, i)) as g:
                        if 'pentiment' in winreg.QueryValueEx(g, 'gameName')[0].lower():
                            out.append(winreg.QueryValueEx(g, 'path')[0])
                except OSError:
                    pass
    except (ImportError, OSError):
        pass
    return out


def normalize(p):
    """Chấp nhận thư mục game, thư mục Pentiment_Data, hoặc đường dẫn Pentiment.exe."""
    p = (p or '').strip().strip('"')
    if p.lower().endswith('.exe'):
        p = os.path.dirname(p)
    if os.path.basename(p.rstrip('\\/')).lower() == 'pentiment_data':
        p = os.path.dirname(p.rstrip('\\/'))
    return p


def candidates():
    out = []
    for p in _steam_libraries() + _gog_paths():
        if os.path.exists(os.path.join(p, 'Pentiment_Data', 'resources.assets')) and p not in out:
            out.append(p)
    for drive in 'CDEFGHIJ':
        for sub in (r'Program Files (x86)\Steam\steamapps\common\Pentiment', r'Program Files\Steam\steamapps\common\Pentiment',
                    r'SteamLibrary\steamapps\common\Pentiment', r'Steam\steamapps\common\Pentiment',
                    r'GOG Games\Pentiment', r'Program Files (x86)\GOG Galaxy\Games\Pentiment',
                    r'Games\Pentiment', r'GAMES\Pentiment', r'XboxGames\Pentiment\Content'):
            p = f'{drive}:\\{sub}'
            if os.path.exists(os.path.join(p, 'Pentiment_Data', 'resources.assets')) and p not in out:
                out.append(p)
    seen, uniq = set(), []
    for p in out:
        k = os.path.normcase(os.path.realpath(p))
        if k not in seen:
            seen.add(k); uniq.append(p)
    return uniq


def check_game(root):
    root = normalize(root)
    if not root or not os.path.isdir(root):
        raise RuntimeError('Chưa chọn thư mục game.')
    data = os.path.join(root, 'Pentiment_Data')
    need = ['resources.assets', 'sharedassets0.assets', r'StreamingAssets\data\languages\enus.xml',
            r'StreamingAssets\exported\basegame\localized\enus\text\text_enus.stringtablebundle']
    for n in need:
        if not os.path.exists(os.path.join(data, n)):
            raise RuntimeError(f'Không thấy {n}. Hãy chọn đúng thư mục chứa Pentiment.exe.')
    if 'WindowsApps' in root:
        raise RuntimeError('Bản Game Pass trong thư mục WindowsApps bị Windows khóa, không vá được.')
    return data


# ---------------------------------------------------------------- vá font
def mb_name(raw):
    ln = struct.unpack_from('<i', raw, 28)[0]
    return raw[32:32 + ln].decode('utf-8', 'replace') if 0 < ln < 100 else ''


def find_fonts(sf, names):
    found = {}
    for pid, o in sf.objects.items():
        if o.type.name == 'MonoBehaviour':
            raw = o.get_raw_data()
            if len(raw) > 200:
                n = mb_name(raw)
                if n in names:
                    found[n] = (pid, o)
    return found


def add_fallback(raw, file_id, path_id):
    p = [m.start() for m in GUID_RE.finditer(raw)][1]
    n, namelen = struct.unpack_from('<ii', raw, p - 8)
    if n != 0 or namelen != 0:
        raise RuntimeError('Cấu trúc font không như dự kiến (có thể game đã được vá trước đó).')
    return raw[:p - 8] + struct.pack('<i', 1) + struct.pack('<iq', file_id, path_id) + raw[p - 4:]


def patch_assets(data, log):
    import UnityPy
    from patch_glyphs import patch_font
    ttf = open(res('assets', 'EBGaramond-Regular.ttf'), 'rb').read()

    # resources.assets: 5 font Latin + font dự phòng
    path = os.path.join(data, 'resources.assets')
    log('Đang đọc resources.assets (có thể mất 1–2 phút)...')
    env = UnityPy.load(path)
    sf = list(env.files.values())[0]
    fonts = find_fonts(sf, set(LATIN + [FALLBACK]))
    miss = [n for n in LATIN + [FALLBACK] if n not in fonts]
    if miss:
        raise RuntimeError(f'Không tìm thấy font: {miss}')
    fb_pid = fonts[FALLBACK][0]
    for o in sf.objects.values():
        if o.type.name == 'Font':
            d = o.read()
            if d.m_Name == 'LiberationSans':
                d.m_FontData = list(ttf); d.save(); log('Đã đặt EB Garamond làm font dự phòng.')
                break
    for n in LATIN:
        pid, o = fonts[n]
        raw = add_fallback(o.get_raw_data(), 0, fb_pid)
        o.set_raw_data(raw)
        log(f'Đang ghép chữ Việt cho {n}...')
        patch_font(env, o, raw=raw, log=log)
    log('Đang ghi resources.assets...')
    open(path + '.new', 'wb').write(sf.save())

    # sharedassets0.assets: MO_Humanist
    path0 = os.path.join(data, 'sharedassets0.assets')
    env0 = UnityPy.load(path0)
    sf0 = list(env0.files.values())[0]
    hum = find_fonts(sf0, {'MO_Humanist'})
    if 'MO_Humanist' not in hum:
        raise RuntimeError('Không tìm thấy font MO_Humanist')
    idx = next((i for i, e in enumerate(sf0.externals, 1) if e.path == 'resources.assets'), None)
    if idx is None:
        e = copy.copy(sf0.externals[0]); e.path = 'resources.assets'
        sf0.externals.append(e); idx = len(sf0.externals)
    pid, o = hum['MO_Humanist']
    raw = add_fallback(o.get_raw_data(), idx, fb_pid)
    o.set_raw_data(raw)
    log('Đang ghép chữ Việt cho MO_Humanist...')
    patch_font(env0, o, raw=raw, log=log)
    open(path0 + '.new', 'wb').write(sf0.save())


def replace_new(data):
    """Thay file gốc bằng file đã vá (sau khi UnityPy đã nhả file)."""
    import gc, time
    gc.collect()
    for n in FILES:
        p = os.path.join(data, n)
        for attempt in range(20):
            try:
                os.replace(p + '.new', p); break
            except PermissionError:
                gc.collect(); time.sleep(0.5)
        else:
            raise RuntimeError(f'Không ghi được {n}. Hãy chắc game đã tắt rồi thử lại.')


# ---------------------------------------------------------------- bản dịch
def install_text(data, log):
    sa = os.path.join(data, 'StreamingAssets')
    src = os.path.join(sa, r'exported\basegame\localized\enus\text\text_enus.stringtablebundle')
    d = json.loads(open(src, 'rb').read().decode('utf-8-sig'))
    tr = json.load(open(res('assets', 'translations.json'), encoding='utf-8'))
    done = total = 0
    for t in d['StringTables']:
        vi = tr.get(t['Name'], {})
        if t.get('UObjectName', '').endswith('_enus'):
            t['UObjectName'] = t['UObjectName'][:-4] + 'vivn'
        for e in t['Entries']:
            total += 1
            v = vi.get(str(e['ID']))
            if v is not None:
                e['DefaultText'] = v; done += 1
    out = os.path.join(sa, r'exported\basegame\localized\vivn\text')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'text_vivn.stringtablebundle'), 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent='\t')
    with open(os.path.join(sa, r'data\languages\vivn.xml'), 'w', encoding='utf-8', newline='') as f:
        f.write(LANG_XML)
    log(f'Đã cài bản dịch: {done}/{total} câu.')


# ---------------------------------------------------------------- cài / gỡ
FILES = ['resources.assets', 'sharedassets0.assets']


def install(root, log):
    root = normalize(root)
    data = check_game(root)
    bk = os.path.join(root, BACKUP)
    if os.path.exists(os.path.join(bk, 'resources.assets')):
        log('Đã có bản sao lưu: khôi phục file gốc trước khi vá lại.')
        for n in FILES:
            shutil.copy2(os.path.join(bk, n), os.path.join(data, n))
    else:
        os.makedirs(bk, exist_ok=True)
        log('Đang sao lưu file gốc...')
        for n in FILES:
            shutil.copy2(os.path.join(data, n), os.path.join(bk, n))
    patch_assets(data, log)
    replace_new(data)
    install_text(data, log)
    json.dump({'version': VERSION}, open(os.path.join(bk, 'installed.json'), 'w'))
    log('XONG! Mở game → Tùy chọn → Ngôn ngữ → Tiếng Việt.')


def uninstall(root, log):
    root = normalize(root)
    data = check_game(root)
    bk = os.path.join(root, BACKUP)
    if not os.path.exists(os.path.join(bk, 'resources.assets')):
        raise RuntimeError('Không thấy bản sao lưu — có thể chưa cài Việt hóa.')
    for n in FILES:
        shutil.copy2(os.path.join(bk, n), os.path.join(data, n))
    sa = os.path.join(data, 'StreamingAssets')
    shutil.rmtree(os.path.join(sa, r'exported\basegame\localized\vivn'), ignore_errors=True)
    x = os.path.join(sa, r'data\languages\vivn.xml')
    if os.path.exists(x):
        os.remove(x)
    shutil.rmtree(bk, ignore_errors=True)
    log('Đã gỡ Việt hóa và khôi phục game về bản gốc.')


# ---------------------------------------------------------------- giao diện
def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext
    w = tk.Tk(); w.title(f'{APP} {VERSION}'); w.geometry('640x430')
    tk.Label(w, text='Thư mục game (chứa Pentiment.exe):').pack(anchor='w', padx=10, pady=(10, 0))
    row = tk.Frame(w); row.pack(fill='x', padx=10)
    found = candidates()
    var = tk.StringVar(value=found[0] if found else '')
    tk.Entry(row, textvariable=var).pack(side='left', fill='x', expand=True)

    def browse():
        p = filedialog.askdirectory(title='Chọn thư mục game Pentiment (chứa Pentiment.exe)')
        if p:
            var.set(normalize(p.replace('/', '\\')))
    tk.Button(row, text='Chọn...', command=browse).pack(side='left', padx=4)
    out = scrolledtext.ScrolledText(w, height=16, state='disabled'); out.pack(fill='both', expand=True, padx=10, pady=8)
    btns = tk.Frame(w); btns.pack(pady=(0, 10))

    def log(msg):
        def f():
            out.configure(state='normal'); out.insert('end', msg + '\n'); out.see('end'); out.configure(state='disabled')
        w.after(0, f)

    def run(fn):
        root = var.get().strip()
        for b in btns.winfo_children():
            b.configure(state='disabled')
        def job():
            try:
                fn(root, log)
            except Exception as e:
                log('LỖI: ' + str(e)); log(traceback.format_exc())
                w.after(0, lambda: messagebox.showerror(APP, str(e)))
            finally:
                w.after(0, lambda: [b.configure(state='normal') for b in btns.winfo_children()])
        threading.Thread(target=job, daemon=True).start()

    tk.Button(btns, text='Cài Việt hóa', width=18, command=lambda: run(install)).pack(side='left', padx=6)
    tk.Button(btns, text='Gỡ Việt hóa', width=18, command=lambda: run(uninstall)).pack(side='left', padx=6)
    log('Hãy tắt game trước khi cài hoặc gỡ.')
    if found:
        log('Đã tự tìm thấy game: ' + found[0] + (f' (và {len(found) - 1} chỗ khác)' if len(found) > 1 else ''))
        log('Nếu không đúng, bấm "Chọn..." để chọn thư mục khác.')
    else:
        log('Không tự tìm thấy game. Hãy chọn thư mục chứa Pentiment.exe.')
        w.after(300, browse)
    w.mainloop()


if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    if len(sys.argv) >= 3 and sys.argv[1] in ('install', 'uninstall'):
        (install if sys.argv[1] == 'install' else uninstall)(sys.argv[2], print)
    else:
        gui()
