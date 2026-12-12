# -*- coding: utf-8 -*-
"""So khớp thuật ngữ glossary giữa bản gốc và bản dịch.
Game gạch chân + hiện chú thích khi nội dung trong thẻ màu trùng quy tắc '!Tên' của thuật ngữ.
In thống kê và ghi glossary_map.json: {thuật ngữ tiếng Anh: tên tiếng Việt}."""
import json, re, glob, os, importlib.util, collections

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAGSPAN = re.compile(r'<(red|blue|green)>(.*?)</\1>', re.S)


def load_vi(name):
    p = os.path.join(HERE, 'vi', name + '.py')
    if not os.path.exists(p):
        return {}
    s = importlib.util.spec_from_file_location('m', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m.T


def load_src(name):
    d = {}
    for l in open(os.path.join(HERE, 'src', name + '.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if l:
            i, _, t = l.partition('\t'); d[int(i)] = t.replace('\\n', '\n')
    return d


gd = json.loads(open(r'D:\GAMES\Pentiment\Pentiment_Data\StreamingAssets\exported\basegame\design\gamedata\bundle.gamedatabundle',
                     encoding='utf-8-sig').read(), strict=False)
tut_src, tut_vi = load_src('game_tutorial'), load_vi('game_tutorial')
terms = {}   # en -> (vi, case_sensitive)
for o in gd['GameDataObjects']:
    if not o['$type'].startswith('Game.GameData.GlossaryTermGameData'):
        continue
    c = o['Components'][0]
    ml = c['MatchLogic']
    en = tut_src.get(ml, '').lstrip('!')
    vi = tut_vi.get(ml, '').lstrip('!')
    if en:
        terms[en] = (vi, c['CaseSensitive'] == 'true')


def match(text, term, cs):
    return text == term if cs else text.lower() == term.lower()


if __name__ == '__main__':
    stats = collections.Counter(); bad = collections.Counter(); examples = collections.defaultdict(set)
    for f in glob.glob(os.path.join(HERE, 'src', '*.txt')):
        name = os.path.basename(f)[:-4]
        src, vi = load_src(name), load_vi(name)
        if name.startswith('game_tutorial'):
            continue
        for i, s in src.items():
            v = vi.get(i, '')
            for en, (vt, cs) in terms.items():
                fl = 0 if cs else re.I
                if re.search(r'(?<!\w)' + re.escape(en) + r'(?!\w)', s, fl):
                    stats['occ'] += 1
                    if re.search(r'(?<!\w)' + re.escape(vt) + r'(?!\w)', v, fl):
                        stats['ok'] += 1
                    else:
                        bad[en] += 1
                        if len(examples[en]) < 3:
                            examples[en].add(v[:80])
    print(stats)
    for en, n in bad.most_common(40):
        print(f'{n:4} {en!r} -> glossary {terms[en][0]!r}; trong thoại: {list(examples[en])[:4]}')
    json.dump({k: v[0] for k, v in terms.items()}, open(os.path.join(HERE, 'glossary_map.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
