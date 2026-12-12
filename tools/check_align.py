# -*- coding: utf-8 -*-
"""Phát hiện bản dịch có thể bị lệch ID: nhiều câu liền nhau có tỉ lệ độ dài bất thường.
python check_align.py            -> quét mọi file vi/*.py có nguồn tương ứng"""
import os, glob, importlib.util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    src = {}
    for line in open(os.path.join(HERE, 'src', name + '.txt'), encoding='utf-8'):
        line = line.rstrip('\n')
        if line:
            i, _, t = line.partition('\t'); src[int(i)] = t.replace('\\n', '\n')
    spec = importlib.util.spec_from_file_location('m', os.path.join(HERE, 'vi', name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return src, m.T


def suspicious(name):
    src, T = load(name)
    run, worst, flagged = 0, 0, []
    for i in sorted(src):
        s, v = src[i], T.get(i, '')
        if len(s) < 25:
            run = 0; continue
        r = len(v) / max(1, len(s))
        if r < 0.45 or r > 2.6:
            run += 1; flagged.append(i)
            worst = max(worst, run)
        else:
            run = 0
    return worst, flagged


if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(HERE, 'vi', '*.py'))):
        name = os.path.basename(f)[:-3]
        if not os.path.exists(os.path.join(HERE, 'src', name + '.txt')):
            continue
        try:
            worst, fl = suspicious(name)
        except Exception as e:
            print('ERR', name, e); continue
        if worst >= 3:
            print(f'{name}: {worst} câu liền nhau bất thường, ví dụ ID {fl[:10]}')
