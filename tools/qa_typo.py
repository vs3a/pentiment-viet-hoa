# -*- coding: utf-8 -*-
"""Quét lỗi đánh máy (đã bỏ thẻ), chỉ báo khi bản gốc không có lỗi tương tự."""
import sys, os, re, glob, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import glossary_check as g

TAG = re.compile(r'<[^>]*>')
QUOTE = '"'
c = collections.Counter(); ex = collections.defaultdict(list)
for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', '*.txt')):
    n = os.path.basename(f)[:-4]
    src, vi = g.load_src(n), g.load_vi(n)
    for i, v in vi.items():
        p = TAG.sub('', v); s = TAG.sub('', src.get(i, ''))
        checks = {
            'hai_dau_cach': re.search(r'\S  +\S', p) and not re.search(r'\S  +\S', s),
            'cach_truoc_dau': re.search(r' [,!?;:]', p) and not re.search(r' [,!?;:]', s),
            'thieu_cach_sau_dau': re.search(r'[,;!?](?=[A-Za-zÀ-ỹ])', p) and not re.search(r'[,;!?](?=[A-Za-z])', s),
            'dau_lap': re.search(r'([,;:])\1', p),
            'chu_viet_lien': re.search(r'[a-zà-ỹ][A-ZĐ][a-zà-ỹ]', p) and not re.search(r'[a-z][A-Z][a-z]', s),
            'ngoac_kep_le': p.count(QUOTE) % 2 == 1 and s.count(QUOTE) % 2 == 0,
            'mat_dau_cuoi_cau': len(s) > 20 and s.rstrip()[-1:] in '.!?' and p.rstrip()[-1:] not in '.!?…"”\'',
        }
        for k, b in checks.items():
            if b:
                c[k] += 1; ex[k].append((n, i, p[:100]))
print(dict(c))
for k in c:
    print('==', k)
    for x in ex[k][:8]:
        print('  ', x)
