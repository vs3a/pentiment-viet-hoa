# -*- coding: utf-8 -*-
"""Ghép glyph tiếng Việt từ glyph có sẵn trong atlas SDF của font TMP.
Mọi phép ghép làm trên mặt nạ nhị phân độ phân giải x4, toạ độ 'pen' (gốc = đường cơ sở,
trục y hướng lên), sau đó dựng lại SDF với cùng độ trải như game."""
import unicodedata
import numpy as np
from scipy import ndimage

S = 4  # siêu lấy mẫu

VN = ('aàáảãạăằắẳẵặâầấẩẫậeèéẻẽẹêềếểễệiìíỉĩịoòóỏõọôồốổỗộơờớởỡợ'
      'uùúủũụưừứửữựyỳýỷỹỵđ')
VN = VN + VN.upper()

ACUTE, GRAVE, HOOK, TILDE, DOT, CIRC, BREVE, HORN = (
    '́', '̀', '̉', '̃', '̣', '̂', '̆', '̛')
TONES = (ACUTE, GRAVE, HOOK, TILDE)


class Shape:
    """Mặt nạ nhị phân + vị trí góc trên-trái (đơn vị pixel x4, y hướng lên)."""
    def __init__(self, m, left, top):
        self.m, self.left, self.top = m, left, top

    def empty(self):
        return not self.m.any()

    def bbox(self):  # (x0, y0_bottom, x1, y1_top) trong toạ độ pen x4
        ys, xs = np.nonzero(self.m)
        return (self.left + xs.min(), self.top - ys.max() - 1,
                self.left + xs.max() + 1, self.top - ys.min())

    def shifted(self, dx, dy):
        return Shape(self.m, self.left + int(round(dx)), self.top + int(round(dy)))

    def trimmed(self):
        ys, xs = np.nonzero(self.m)
        return Shape(self.m[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
                     self.left + xs.min(), self.top - ys.min())


def union(*shapes):
    shapes = [s for s in shapes if s is not None and not s.empty()]
    L = min(s.left for s in shapes); T = max(s.top for s in shapes)
    R = max(s.left + s.m.shape[1] for s in shapes); B = min(s.top - s.m.shape[0] for s in shapes)
    out = np.zeros((T - B, R - L), bool)
    for s in shapes:
        y = T - s.top; x = s.left - L
        out[y:y + s.m.shape[0], x:x + s.m.shape[1]] |= s.m
    return Shape(out, L, T)


def subtract(a, b, grow=2):
    """Phần của a không thuộc b (b được nở thêm 'grow' pixel x1)."""
    u = union(a, b)
    def place(s):
        z = np.zeros_like(u.m); y = u.top - s.top; x = s.left - u.left
        z[y:y + s.m.shape[0], x:x + s.m.shape[1]] = s.m; return z
    bm = ndimage.binary_dilation(place(b), iterations=grow * S)
    r = place(a) & ~bm
    lab, n = ndimage.label(r)
    if n:  # bỏ các mảnh vụn
        sizes = ndimage.sum(r, lab, range(1, n + 1))
        keep = [i + 1 for i, sz in enumerate(sizes) if sz > 0.15 * sizes.max()]
        r = np.isin(lab, keep)
    return Shape(r, u.left, u.top).trimmed()


def scaled(shape, k, thicken=0):
    m = ndimage.zoom(shape.m.astype(float), k, order=1) > 0.5
    if thicken > 0:
        m = np.pad(m, thicken + 1)
        m = ndimage.binary_dilation(m, iterations=thicken)
        return Shape(m, shape.left, shape.top).trimmed()
    return Shape(m, shape.left, shape.top).trimmed()


def stroke_width(shape):
    d = ndimage.distance_transform_edt(shape.m)
    return 2 * np.percentile(d[d > 0], 90)


class Composer:
    def __init__(self, font, atlas):
        """atlas: mảng float 0..1, hàng 0 = trên cùng (giống ảnh PNG)."""
        self.f, self.A, self.P = font, atlas, font.padding
        self.spread = font.padding + 1
        self.cache = {}
        self._marks()

    # ---- đọc glyph từ atlas ----
    def shape(self, ch):
        if ch in self.cache:
            return self.cache[ch]
        g = self.f.glyph_of(ch)
        if g is None:
            return None
        P, H = self.P, self.A.shape[0]
        y0 = H - (g['ry'] + g['rh']) - P; x0 = g['rx'] - P
        crop = self.A[y0:y0 + g['rh'] + 2 * P, x0:x0 + g['rw'] + 2 * P]
        m = ndimage.zoom(crop, S, order=1) >= 0.5
        sh = Shape(m, int(round((g['bx'] - P) * S)), int(round((g['by'] + P) * S))).trimmed()
        self.cache[ch] = sh
        return sh

    def has(self, ch):
        return self.f.glyph_of(ch) is not None

    # ---- tách dấu ----
    def _marks(self):
        self.mk = {}
        for case, base in (('l', 'a'), ('u', 'A')):
            b = self.shape(base)
            M = {}
            for mark, ref in ((ACUTE, 'áÁ'), (GRAVE, 'àÀ'), (TILDE, 'ãÃ'), (CIRC, 'âÂ'), (BREVE, 'ăĂ')):
                M[mark] = subtract(self.shape(ref[case == 'u']), b)
            # dấu nặng: ưu tiên ạ/Ạ, nếu không có thì ẹ/Ẹ, ọ/Ọ
            for pair in ('ạẠ', 'ẹẸ', 'ọỌ', 'ụỤ'):
                c = pair[case == 'u']
                if self.has(c):
                    bb = self.shape(unicodedata.normalize('NFD', c)[0])
                    d = subtract(self.shape(c), bb)
                    # căn lại theo tâm của 'a'/'A'
                    d = d.shifted(self.center(b) - self.center(bb), 0)
                    M[DOT] = d; break
            M[HOOK] = self._hook(case, M[ACUTE])
            M[HORN] = self._horn(case, M[ACUTE])
            self.mk[case] = M
        bar = subtract(self.shape('ħ'), self.shape('h'))
        self.dbar = bar

    def _hook(self, case, acute):
        q = self.shape('?')
        lab, n = ndimage.label(q.m)
        sizes = ndimage.sum(q.m, lab, range(1, n + 1))
        body = Shape(lab == (np.argmax(sizes) + 1), q.left, q.top).trimmed()   # bỏ dấu chấm
        ab = acute.bbox()
        target_h = (ab[3] - ab[1]) * 1.05
        bb = body.bbox(); k = target_h / (bb[3] - bb[1])
        h = scaled(body, k)
        need = stroke_width(acute) * 0.8 - stroke_width(h)
        if need > 0:
            h = scaled(h, 1.0, thicken=int(round(need / 2)))
        hb = h.bbox()
        # đặt ở vị trí dấu sắc
        return h.shifted((ab[0] + ab[2]) / 2 - (hb[0] + hb[2]) / 2, ab[1] - hb[1])

    def _horn(self, case, acute):
        q = self.shape('‘') or self.shape(',')
        ref = self.shape('o' if case == 'l' else 'O')
        rb = ref.bbox(); qb = q.bbox(); ab = acute.bbox()
        oh, ow = rb[3] - rb[1], rb[2] - rb[0]
        qh, qw = qb[3] - qb[1], qb[2] - qb[0]
        target_h = min(oh * (0.62 if case == 'l' else 0.45), (ab[3] - ab[1]) * 1.4)
        k = min(target_h / qh, ow * 0.42 / qw)
        h = scaled(q, k)
        need = stroke_width(acute) * 0.8 - stroke_width(h)
        if need > 0:
            h = scaled(h, 1.0, thicken=int(round(need / 2)))
        return h

    @staticmethod
    def _overlap(a, b):
        y0 = min(a.top, b.top); y1 = max(a.top - a.m.shape[0], b.top - b.m.shape[0])
        x0 = max(a.left, b.left); x1 = min(a.left + a.m.shape[1], b.left + b.m.shape[1])
        if x1 <= x0 or y0 <= y1:
            return 0
        pa = a.m[a.top - y0:a.top - y1, x0 - a.left:x1 - a.left]
        pb = b.m[b.top - y0:b.top - y1, x0 - b.left:x1 - b.left]
        return int((pa & pb).sum())

    @staticmethod
    def center(sh):
        b = sh.bbox(); return (b[0] + b[2]) / 2

    # ---- ghép ----
    def compose(self, ch):
        d = unicodedata.normalize('NFD', ch)
        if ch in 'đĐ':
            d = 'd' if ch == 'đ' else 'D'
        base, marks = d[0], list(d[1:])
        upper = base.isupper()
        M = self.mk['u' if upper else 'l']
        if base in 'dD':
            b = self.shape(base)
            bar = self.dbar
            if base == 'd':
                # tâm thân dọc của d: các cột có pixel phía trên x-height
                xh = self.shape('x').bbox()[3]
                br = bar.bbox()
                def stem_at(y):
                    r = int(b.top - y)
                    band = b.m[max(0, r - 2 * S):r + 2 * S]
                    cols = np.nonzero(band.any(axis=0))[0]
                    return b.left + (cols.min() + cols.max()) / 2
                # thân d cong/nghiêng (kiểu gothic, viết tay) -> dùng ð có sẵn
                lo, hi = stem_at(xh + 0.2 * (b.top - xh)), stem_at(xh + 0.8 * (b.top - xh))
                if abs(hi - lo) > 1.2 * stroke_width(b) and self.has('ð'):
                    return self.shape('ð')
                # độ cao gạch: giữa x-height và đỉnh chữ d
                cy = xh + 0.5 * (b.top - xh)
                stem = stem_at(cy)
                bar = bar.shifted(stem - (br[0] + br[2]) / 2, cy - (br[1] + br[3]) / 2)
                if self._overlap(b, bar) < 4 * S * S and self.has('ð'):
                    return self.shape('ð')
            return union(b, bar)
        body = self.shape('ı' if base == 'i' else base)
        refb = self.shape('A' if upper else 'a')
        dx = self.center(body) - self.center(refb)
        parts = [body]
        above = None       # dấu mũ/trăng đã có
        bb = body.bbox()
        # dùng sẵn chữ tiền tổ hợp nếu có (vd ê, ô, â, ă)
        if marks and marks[0] in (CIRC, BREVE):
            m0 = marks.pop(0)
            cap = M[m0].shifted(dx, 0)
            pre = unicodedata.normalize('NFC', base + m0)
            if self.has(pre):
                full = self.shape(pre)
                parts = [full]
                cap = subtract(full, body)
            else:
                parts.append(cap)
            above = (m0, cap)
        if marks and marks[0] == HORN:
            marks.pop(0)
            horn = M[HORN]; hb = horn.bbox()
            # đặt râu ở vai phải, nhô lên trên đỉnh chữ ~45% chiều cao râu
            tx = bb[2] - hb[0]
            ty = bb[3] + (hb[3] - hb[1]) * 0.45 - hb[3]
            # dịch trái dần cho tới khi râu dính vào thân chữ
            for _ in range(60 * S):
                h2 = horn.shifted(tx, ty)
                if self._overlap(body, h2) > 6 * S * S:
                    break
                tx -= 1
            parts.append(horn.shifted(tx, ty))
        for mk in marks:
            if mk == DOT:
                dot = M[DOT].shifted(dx, 0)
                if base in 'yY' and base == 'y':
                    db = dot.bbox(); dot = dot.shifted(0, bb[1] - db[3] - 2 * S)
                parts.append(dot)
                continue
            tone = M[mk].shifted(dx, 0)
            if above is None:
                parts.append(tone)
                continue
            kind, cap = above
            cb = cap.bbox(); tb = tone.bbox()
            if kind == CIRC and mk != TILDE:
                # đặt lệch phải, cao hơn đỉnh dấu mũ một chút
                k = 0.8
                tone = scaled(tone, k); tb = tone.bbox()
                tx = cb[2] - (cb[2] - cb[0]) * 0.18 - tb[0]
                ty = cb[1] + (cb[3] - cb[1]) * 0.45 - tb[1]
                parts.append(tone.shifted(tx, ty))
            else:
                k = 0.8 if mk == TILDE else 0.85
                tone = scaled(tone, k); tb = tone.bbox()
                gap = 2.5 * S
                tx = (cb[0] + cb[2]) / 2 - (tb[0] + tb[2]) / 2
                ty = cb[3] + gap - tb[1]
                parts.append(tone.shifted(tx, ty))
        return union(*parts)

    # ---- dựng SDF ----
    def sdf(self, shape):
        """Trả về (bitmap uint8 có padding, metrics) ở độ phân giải x1."""
        P = self.P
        sh = shape.trimmed()
        # căn lưới x1
        L = int(np.floor(sh.left / S)); T = int(np.ceil(sh.top / S))
        w1 = int(np.ceil((sh.left + sh.m.shape[1]) / S)) - L
        h1 = T - int(np.floor((sh.top - sh.m.shape[0]) / S))
        W, Hh = (w1 + 2 * P) * S, (h1 + 2 * P) * S
        m = np.zeros((Hh, W), bool)
        y = (T + P) * S - sh.top; x = sh.left - (L - P) * S
        m[y:y + sh.m.shape[0], x:x + sh.m.shape[1]] = sh.m
        dist = ndimage.distance_transform_edt(~m) - ndimage.distance_transform_edt(m)
        # lấy mẫu tại tâm pixel x1
        dd = dist.reshape(h1 + 2 * P, S, w1 + 2 * P, S).mean(axis=(1, 3)) / S
        v = np.clip(0.5 - dd / (2 * self.spread), 0, 1)
        bmp = (v * 255 + 0.5).astype(np.uint8)
        return bmp, dict(w=float(w1), h=float(h1), bx=float(L), by=float(T))
