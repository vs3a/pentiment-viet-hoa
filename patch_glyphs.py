# -*- coding: utf-8 -*-
"""Thêm glyph tiếng Việt (ghép từ chính font) vào các font TMP của Pentiment.
Cách dùng: python patch_glyphs.py <file .assets> <path_id font> [<path_id font> ...]
Ghi ra <file>.new; kiểm tra rồi đổi tên thủ công."""
import sys, struct, unicodedata
import numpy as np
import UnityPy
from tmpfont import FontAsset
from vncompose import Composer, VN


def atlas_bottom_up(tex):
    """Ảnh atlas Alpha8 dạng mảng uint8, hàng 0 = đáy (đúng thứ tự dữ liệu Unity)."""
    data = tex.get_image_data() if hasattr(tex, 'get_image_data') else tex.image_data
    return np.frombuffer(bytes(data), np.uint8).reshape(tex.m_Height, tex.m_Width).copy()


def patch_font(env, font_obj, raw=None, log=print):
    f = FontAsset(raw if raw is not None else font_obj.get_raw_data())
    objs = dict(font_obj.assets_file.objects)   # chỉ đối tượng trong cùng file
    fid, tex_pid = f.atlas_tex[0]
    assert fid == 0, 'atlas ở file khác'
    tobj = objs[tex_pid]; tex = tobj.read()
    assert tex.m_TextureFormat == 1 and tex.m_Width == f.atlas_w, (tex.m_TextureFormat, tex.m_Width)
    old_h = tex.m_Height
    assert old_h == f.atlas_h, 'font đã được vá?'
    bu = atlas_bottom_up(tex)
    A = bu[::-1].astype(float) / 255         # top-down cho Composer
    C = Composer(f, A)
    P = f.padding
    todo = [c for c in VN if f.glyph_of(c) is None]
    W = f.atlas_w
    region = np.zeros((old_h, W), np.uint8)    # nửa mới, hàng 0 = đáy của nửa mới
    x = y = rowh = 0
    gi = max(f.glyphs) + 1
    new_g, new_c = [], []
    for ch in todo:
        sh = C.compose(ch)
        bmp, m = C.sdf(sh)
        hh, ww = bmp.shape
        if x + ww > W:
            x = 0; y += rowh; rowh = 0
        assert y + hh <= old_h, 'hết chỗ trong atlas'
        region[y:y + hh, x:x + ww] = bmp[::-1]
        base = 'd' if ch == 'đ' else unicodedata.normalize('NFD', ch)[0]
        bg = f.glyph_of(base)
        # râu ơ/ư nhô ra phải: chỉ nới một phần để không hở chữ
        over = m['bx'] + m['w'] - bg['adv']
        adv = bg['adv'] + (max(0.0, over - 2.0) * 0.35 if '̛' in unicodedata.normalize('NFD', ch) else 0.0)
        new_g.append(dict(index=gi, w=m['w'], h=m['h'], bx=m['bx'], by=m['by'], adv=adv,
                          rx=x + P, ry=old_h + y + P, rw=int(m['w']), rh=int(m['h'])))
        new_c.append((ord(ch), gi))
        gi += 1
        x += ww; rowh = max(rowh, hh)
    new_h = old_h * 2
    font_obj.set_raw_data(f.build(new_g, new_c, atlas_h=new_h))
    # texture: dữ liệu cũ + nửa mới, lưu inline trong file .assets
    data = bu.tobytes() + region.tobytes()
    tex.m_Height = new_h
    tex.m_CompleteImageSize = len(data)
    tex.m_StreamData.path = ''
    tex.m_StreamData.offset = 0
    tex.m_StreamData.size = 0
    tex.image_data = data
    tex.save()
    # material: cập nhật _TextureHeight
    mfid, mpid = f.material[0], f.material[1]
    if mfid == 0 and mpid in objs:
        mat = objs[mpid].read()
        fl = mat.m_SavedProperties.m_Floats
        for i, kv in enumerate(fl):
            k, v = kv
            if k == '_TextureHeight':
                fl[i] = (k, float(new_h))
        mat.save()
    log(f'{f.name}: +{len(new_g)} chữ, atlas {W}x{new_h}')
    return ''.join(todo)


def main():
    path = sys.argv[1]; pids = [int(a) for a in sys.argv[2:]]
    env = UnityPy.load(path)
    sf = list(env.files.values())[0]
    objs = dict(sf.objects)
    for pid in pids:
        patch_font(env, objs[pid])
    open(path + '.new', 'wb').write(sf.save())
    print('ghi', path + '.new')


if __name__ == '__main__':
    main()
