# -*- coding: utf-8 -*-
"""Kiểm tra một file dịch: python check_vi.py <tên bảng (vd conversations_act1_act1_clara_intro)>
In OK nếu: cú pháp đúng, đủ mọi ID, thẻ/chỗ trống khớp, số lượng \\n khớp."""
import sys, re, os, importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = re.compile(r'</?[a-z]+(?:=[^>]*)?>|\{\d+[^}]*\}')


def check(name):
    name = name.replace('/', '_')
    if name.endswith('.py') or name.endswith('.txt'):
        name = name.rsplit('.', 1)[0]
    src = {}
    with open(os.path.join(HERE, 'src', name + '.txt'), encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line:
                continue
            i, _, t = line.partition('\t')
            src[int(i)] = t.replace('\\n', '\n')
    path = os.path.join(HERE, 'vi', name + '.py')
    try:
        spec = importlib.util.spec_from_file_location('m', path)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    except Exception as e:
        return [f'Lỗi cú pháp/đọc file: {e}']
    T = m.T
    errs = []
    missing = [i for i in src if i not in T]
    if missing:
        errs.append(f'Thiếu {len(missing)} ID: {missing[:30]}')
    extra = [i for i in T if i not in src]
    if extra:
        errs.append(f'ID không có trong nguồn: {extra[:30]}')
    for i, s in src.items():
        if i not in T:
            continue
        v = T[i]
        if not isinstance(v, str):
            errs.append(f'#{i}: không phải chuỗi'); continue
        a, b = sorted(TAG.findall(s)), sorted(TAG.findall(v))
        if a != b:
            errs.append(f'#{i}: thẻ không khớp {a} != {b}')
        if s.count('\n') != v.count('\n'):
            errs.append(f'#{i}: số xuống dòng {s.count(chr(10))} != {v.count(chr(10))}')
        if s.strip() and not v.strip():
            errs.append(f'#{i}: bản dịch rỗng')
        if s.strip() and v.strip() == s.strip() and re.search(r'[a-z]{3,} [a-z]{3,} [a-z]{3,}', s) and not s.startswith('<'):
            errs.append(f'#{i}: có vẻ chưa dịch (giống hệt nguồn)')
    return errs


if __name__ == '__main__':
    bad = 0
    for n in sys.argv[1:]:
        e = check(n)
        if e:
            bad += 1
            print(f'== {n}: {len(e)} lỗi'); print('\n'.join('  ' + x for x in e[:40]))
        else:
            print(f'{n}: OK')
    sys.exit(1 if bad else 0)
