# -*- coding: utf-8 -*-
"""Dựng ảnh xem trước chữ tiếng Việt ghép cho một font."""
import sys, numpy as np
from PIL import Image
from vncompose import Composer, VN
from tmpfont import FontAsset

def render_line(text, get, f, P, scale=1.0):
    pen = 10.0; base = int(f.ascent + 60); H = int(f.ascent - f.descent + 120)
    W = 120 + int(sum(get(c)[1]['adv'] if get(c) else 30 for c in text))
    canvas = np.zeros((H, W))
    for c in text:
        r = get(c)
        if r is None:
            pen += 30; continue
        bmp, m = r
        x = int(round(pen + m['bx'])) - P; y = int(round(base - m['by'])) - P
        h, w = bmp.shape
        ys, xs = max(0, -y), max(0, -x)
        canvas[y + ys:y + h, x + xs:x + w] = np.maximum(canvas[y + ys:y + h, x + xs:x + w], bmp[ys:, xs:] / 255)
        pen += m['adv']
    img = np.clip((canvas - 0.47) / 0.06, 0, 1)
    return 1 - img

def main(font_raw, atlas_png, out, lines):
    f = FontAsset(open(font_raw, 'rb').read())
    A = np.array(Image.open(atlas_png))[:, :, 3].astype(float) / 255
    C = Composer(f, A)
    P = f.padding; H = A.shape[0]
    new = {}
    def get(c):
        g = f.glyph_of(c)
        if g:
            y0 = H - (g['ry'] + g['rh']) - P; x0 = g['rx'] - P
            bmp = (A[y0:y0 + g['rh'] + 2 * P, x0:x0 + g['rw'] + 2 * P] * 255).astype(np.uint8)
            return bmp, g
        if c not in VN:
            return None
        if c not in new:
            bmp, m = C.sdf(C.compose(c))
            base = f.glyph_of(__import__('unicodedata').normalize('NFD', c)[0])
            m['adv'] = base['adv'] if base else m['w'] + 4
            new[c] = (bmp, m)
        return new[c]
    rows = [render_line(t, get, f, P) for t in lines]
    W = max(r.shape[1] for r in rows)
    sheet = np.ones((sum(r.shape[0] for r in rows), W))
    y = 0
    for r in rows:
        sheet[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0]
    Image.fromarray((sheet * 255).astype(np.uint8)).save(out)
    print('missing composed:', ''.join(new))

if __name__ == '__main__':
    LINES = ['a à á ả ã ạ ă ằ ắ ẳ ẵ ặ â ầ ấ ẩ ẫ ậ',
             'e è é ẻ ẽ ẹ ê ề ế ể ễ ệ i ì í ỉ ĩ ị',
             'o ò ó ỏ õ ọ ô ồ ố ổ ỗ ộ ơ ờ ớ ở ỡ ợ',
             'u ù ú ủ ũ ụ ư ừ ứ ử ữ ự y ỳ ý ỷ ỹ ỵ đ',
             'A Ả Ạ Ằ Ắ Ẳ Ẵ Ặ Ầ Ấ Ẩ Ẫ Ậ Ẻ Ề Ế Ể Ễ Ệ',
             'Ỉ Ỏ Ồ Ố Ổ Ỗ Ộ Ơ Ờ Ớ Ở Ỡ Ợ Ủ Ư Ừ Ứ Ử Ữ Ự Ỷ Ỵ Đ',
             'Tiếng Việt - Nam tước - Giờ ăn - Đội ngũ thực hiện',
             'Người thư ký đã chứng kiến mọi chuyện ở tu viện.']
    main(sys.argv[1], sys.argv[2], sys.argv[3], LINES)
