# -*- coding: utf-8 -*-
"""Đọc/ghi TMP_FontAsset (TextMeshPro 3.0.x, bản build IL2CPP của Pentiment) từ dữ liệu thô.
Bố cục đã giải mã:
  name, m_Version, FaceInfo(faceIndex, family, style, pointSize, scale, 15 float),
  material PPtr, sourceFontFileGUID, sourceFontFile PPtr, atlasPopulationMode,
  2 int, GlyphTable[48B], CharacterTable[16B], AtlasTextures[PPtr], atlasTextureIndex,
  isMultiAtlas, clearDynamic, atlasWidth, atlasHeight, padding, renderMode, UsedGlyphRects..."""
import struct

def _str_end(raw, off):
    n = struct.unpack_from('<i', raw, off)[0]
    e = off + 4 + n
    return e + (-e) % 4

class FontAsset:
    def __init__(self, raw):
        self.raw = raw
        off = _str_end(raw, 0x1c)              # m_Name
        self.name = raw[0x20:0x20 + struct.unpack_from('<i', raw, 0x1c)[0]].decode()
        off = _str_end(raw, off)               # m_Version
        off += 4                               # faceIndex
        off = _str_end(raw, off)               # family
        off = _str_end(raw, off)               # style
        self.point_size = struct.unpack_from('<i', raw, off)[0]
        self.face_off = off
        f = struct.unpack_from('<16f', raw, off + 4)
        (self.scale, self.line_height, self.ascent, self.cap, self.mean, self.baseline,
         self.descent) = f[:7]
        off += 4 + 16 * 4
        self.material = struct.unpack_from('<iq', raw, off); off += 12
        off = _str_end(raw, off)               # GUID
        off += 12                              # source font PPtr
        self.population_mode = struct.unpack_from('<i', raw, off)[0]; off += 4
        off += 8
        self.glyph_off = off
        n = struct.unpack_from('<i', raw, off)[0]
        self.glyphs = {}
        for i in range(n):
            v = struct.unpack_from('<I5f4if i', raw, off + 4 + i * 48)
            self.glyphs[v[0]] = dict(w=v[1], h=v[2], bx=v[3], by=v[4], adv=v[5],
                                     rx=v[6], ry=v[7], rw=v[8], rh=v[9], scale=v[10], atlas=v[11])
        off += 4 + n * 48
        self.char_off = off
        n = struct.unpack_from('<i', raw, off)[0]
        self.chars = {}
        for i in range(n):
            t, u, g, s = struct.unpack_from('<iIIf', raw, off + 4 + i * 16)
            self.chars[u] = g
        off += 4 + n * 16
        self.tail_off = off                    # AtlasTextures...
        n = struct.unpack_from('<i', raw, off)[0]
        self.atlas_tex = [struct.unpack_from('<iq', raw, off + 4 + i * 12) for i in range(n)]
        off += 4 + n * 12
        off += 12                              # atlasTextureIndex, isMulti, clearDynamic
        self.atlas_wh_off = off
        self.atlas_w, self.atlas_h, self.padding, self.render_mode = struct.unpack_from('<4i', raw, off)

    def glyph_of(self, ch):
        g = self.chars.get(ord(ch))
        return None if g is None else self.glyphs[g]

    def build(self, new_glyphs, new_chars, atlas_h=None):
        """new_glyphs: list of dict (có 'index'); new_chars: list (unicode, glyph_index)."""
        raw = self.raw
        ng = len(self.glyphs) + len(new_glyphs)
        gbytes = raw[self.glyph_off + 4:self.char_off]
        for g in new_glyphs:
            gbytes += struct.pack('<I5f4if i', g['index'], g['w'], g['h'], g['bx'], g['by'], g['adv'],
                                  g['rx'], g['ry'], g['rw'], g['rh'], 1.0, 0)
        nc = len(self.chars) + len(new_chars)
        cbytes = raw[self.char_off + 4:self.tail_off]
        for u, gi in new_chars:
            cbytes += struct.pack('<iIIf', 1, u, gi, 1.0)
        tail = bytearray(raw[self.tail_off:])
        if atlas_h:
            struct.pack_into('<i', tail, self.atlas_wh_off - self.tail_off + 4, atlas_h)
        return (raw[:self.glyph_off] + struct.pack('<i', ng) + gbytes +
                struct.pack('<i', nc) + cbytes + bytes(tail))
