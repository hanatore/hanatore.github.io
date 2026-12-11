# -*- coding: utf-8 -*-
"""2026-12-11 14:00枠: 買取サムライの当日買取表（X投稿 2131252644958413028）を反映。

取得（2026-12-11 14:09〜14:20 JST・pbs.twimg.com から orig 原寸DL）:
  https://x.com/kaitori_samurai/status/2131252644958413028 （2026-12-11 14:00:01 JST）
  添付画像4枚＝ポケモン①（メガ/SV）、ポケモン②（旧弾・スペシャル/パック/プロモ）、
  ワンピース、ドラゴンボール・その他（FB/ユニアリ/遊戯王）
  セルごとにトリミング拡大し、絵柄・セット名・シュリンク有無・価格を1件ずつ目視照合
  （ポケカは assets/boxes の実物画像と並べて同定）。

結果:
  ポケカ18SKU（収録分すべて表にあり）:
    30th 18,500/16,000 -> 18,500/16,500（無 +500）
    ストームエメラルダ 7,000/5,500 -> 7,100/5,700
    アビスアイ 6,700/5,600 -> 7,000/5,700
    ニンジャスピナー 6,300 -> 6,500（無5,800据え置き）
    ムニキスゼロ 6,300 -> 6,500（無5,800据え置き）
    メガドリームex 10,800/9,000 -> 11,000/9,500
    インフェルノX 12,800 -> 13,000（無10,000据え置き）
    メガブレイブ 6,800/5,400 -> 7,000/5,800
    メガシンフォニア 6,800/5,400 -> 7,000/5,800
    ロケット団の栄光 17,500 -> 18,000（シュリンク無は×切＝買取不可のまま）
    テラスタルフェスex 14,000/13,000 -> 14,500/13,500
    超電ブレイカー 22,000/15,000 -> 22,000/20,000（無 +5,000）
    151 35,000/30,000 -> 36,000/30,000
    ハドウシーカー6,600/5,800・ブラックボルト19,000/16,000・ホワイトフレア18,000/15,500・
    熱風のアリーナ16,000/12,000・楽園ドラゴーナ14,300（単一価格）は据え置き
  ワンピ12SKU（収録分すべて表にあり）:
    OP-18 6,400（-400）／OP-17 8,600（+100）／EB-03 11,000（+500）／
    EB-05 7,500・OP-16 7,200・EB-04 13,000・PRB-02 9,000・EB-02 19,000・
    PRB-01 17,000・EB-01 17,000・OP-05 33,000・OP-01 27,000 は据え置き
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-11'
SLOT = '12/11 14:00'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
URL = 'https://x.com/kaitori_samurai/status/2131252644958413028'
NOTE = ('買取サムライ X 12/11 14:00「12/11本日の買取価格です」買取価格表画像4枚'
        '（pbs.twimg.comから原寸DL→絵柄・セット名・シュリンク有無・価格を1件ずつ目視照合）')

# (box id, cond) -> price
NEW = {
    ('hadou', 'sealed'): 6600, ('hadou', 'opened'): 5800,
    ('30th', 'sealed'): 18500, ('30th', 'opened'): 16500,
    ('stormemerald', 'sealed'): 7100, ('stormemerald', 'opened'): 5700,
    ('abysseye', 'sealed'): 7000, ('abysseye', 'opened'): 5700,
    ('ninjaspinner', 'sealed'): 6500, ('ninjaspinner', 'opened'): 5800,
    ('munikis', 'sealed'): 6500, ('munikis', 'opened'): 5800,
    ('megadream', 'sealed'): 11000, ('megadream', 'opened'): 9500,
    ('infernox', 'sealed'): 13000, ('infernox', 'opened'): 10000,
    ('megabrave', 'sealed'): 7000, ('megabrave', 'opened'): 5800,
    ('megasymphonia', 'sealed'): 7000, ('megasymphonia', 'opened'): 5800,
    ('blackbolt', 'sealed'): 19000, ('blackbolt', 'opened'): 16000,
    ('whiteflare', 'sealed'): 18000, ('whiteflare', 'opened'): 15500,
    ('rocket', 'sealed'): 18000,
    ('heatwave', 'sealed'): 16000, ('heatwave', 'opened'): 12000,
    ('terastal', 'sealed'): 14500, ('terastal', 'opened'): 13500,
    ('supervolt', 'sealed'): 22000, ('supervolt', 'opened'): 20000,
    ('paradise', 'sealed'): 14300,
    ('f151', 'sealed'): 36000, ('f151', 'opened'): 30000,
    ('op18', 'sealed'): 6400,
    ('eb05', 'sealed'): 7500,
    ('op17', 'sealed'): 8600,
    ('op16', 'sealed'): 7200,
    ('eb04', 'sealed'): 13000,
    ('eb03', 'sealed'): 11000,
    ('prb02', 'sealed'): 9000,
    ('eb02', 'sealed'): 19000,
    ('prb01', 'sealed'): 17000,
    ('eb01', 'sealed'): 17000,
    ('op05', 'sealed'): 33000,
    ('op01', 'sealed'): 27000,
}

# 安全確認: サムライの全 offer が表で確認済みであること（取りこぼし検知）
missing = []
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'samurai' or o.get('type') != 'buy':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        if key not in NEW:
            missing.append(key)
assert not missing, f'unmapped samurai offers: {missing}'
ids = {b['id'] for b in d['boxes']}
assert all(k[0] in ids for k in NEW), 'unknown box id in NEW'


def ranks(box_id, cond):
    """同一BOX・同一コンディションの買取価格を高い順に並べ、サムライの順位と値を返す。"""
    b = next(x for x in d['boxes'] if x['id'] == box_id)
    rows = sorted(
        [(o['price'], o['storeId']) for o in b['offers']
         if o.get('type') == 'buy' and (o.get('cond') or 'sealed') == cond],
        reverse=True)
    if not rows:
        return None, []
    vals = [p for p, _ in rows]
    mine = next((p for p, s in rows if s == 'samurai'), None)
    if mine is None:
        return None, rows
    rank = 1 + len([p for p in vals if p > mine])
    tie = len([p for p in vals if p == mine])
    return (rank, tie, mine), rows


changed = []
before_rank = {}
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'samurai' or o.get('type') != 'buy':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        newp = NEW[key]
        cond = key[1]
        if o.get('price') != newp:
            before_rank[(b['id'], cond)] = ranks(b['id'], cond)
            changed.append((b['id'], b['name'], cond, o.get('price'), newp))

        o['price'] = newp
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = URL
        o['note'] = NOTE

print('=== changes (%d) ===' % len(changed))
for bid, name, cond, old, new in sorted(changed, key=lambda x: (x[0], x[2])):
    print(f'{bid:14s} {name} [{cond}] {old:,} -> {new:,}')

print('\n=== ranks (after) ===')
for bid, name, cond, old, new in sorted(changed, key=lambda x: (x[0], x[2])):
    after, rows = ranks(bid, cond)
    print(f'{bid:14s} [{cond}] {new:,}  順位 {after[0]}位（同額{after[1]}店）  '
          f'top: ' + ', '.join(f'{s}:{p:,}' for p, s in rows[:4]))

if '--write' not in __import__('sys').argv:
    print('\n(dry run: --write で data.json に保存)')
    raise SystemExit(0)

N = {
    'id': 'notice-1211-1400-samurai',
    'date': SLOT,
    'shop': '買取サムライ（大須）',
    'storeId': 'samurai',
    'game': '',
    'title': ('買取サムライ 12/11 14:00表：OP-17 8,500→8,600で単独1位、メガドリームex 10,800→11,000で2位タイ・'
              'EB-03 10,500→11,000で1位タイ、超電ブレイカー無15,000→20,000（ポケカ18SKU・ワンピ12SKU全件）'),
    'body': (
        '14:00:01の買取サムライ投稿「12/11本日の買取価格です」に付いていた買取価格表4枚（ポケモン①メガ/SV・ポケモン②旧弾・ワンピース・DBその他）を'
        'pbs.twimg.comから原寸で取り込み、ハナトレに収録しているポケカ18SKU・ワンピ12SKUがすべて表にあることを確かめて、'
        'セット名・絵柄・シュリンク有無・価格を1件ずつ目視照合しました（ポケカはassets/boxesの実物画像と並べて同定）。値上がり20件・値下がり1件です。'
        'ポケカはメガドリームexが有10,800→11,000・無9,000→9,500円（有はシンソクと同額の2位タイ、1位買取ひよこ11,100、3位EXPO 10,900）、'
        'アビスアイ6,700→7,000円（3位タイ、1位シンソク/ブルロケ7,200）、ストームエメラルダ有7,000→7,100・無5,500→5,700円（有は2位タイ）、'
        'メガブレイブ・メガシンフォニアが有6,800→7,000・無5,400→5,800円、ニンジャスピナー・ムニキスゼロが6,300→6,500円、'
        'インフェルノX 12,800→13,000円、テラスタルフェスex有14,000→14,500・無13,000→13,500円、151 35,000→36,000円、'
        'ロケット団の栄光17,500→18,000円（シュリンク無しは引き続き買取不可）、'
        '超電ブレイカーはシュリンク有22,000円据え置きで無15,000→20,000円、30th CELEBRATIONは有18,500円据え置きで無16,000→16,500円です。'
        'ハドウシーカー6,600/5,800・ブラックボルト19,000/16,000・ホワイトフレア18,000/15,500・熱風のアリーナ16,000/12,000・楽園ドラゴーナ14,300は据え置きです。'
        'ワンピはOP-17 世界最強の戦士が8,500→8,600円で単独1位（同額2位EXPO大須8,600→3位買取ひよこ8,400）、'
        'EB-03 Heroines Editionが10,500→11,000円で1位タイ（トレカバンク・ラントゥ・ブルロケと同額）、'
        'OP-18 神の支配は6,800→6,400円へ下げて4位→6位タイになりました。EB-05 7,500・OP-16 7,200・EB-04 13,000・PRB-02 9,000・'
        'EB-02 19,000・PRB-01 17,000・EB-01 17,000・OP-05 33,000・OP-01 27,000は据え置きです。'
        '店の告知は20ボックス以上で送料無料（対象は通常弾のみ、12/10の10ボックスから変更）、パックはサーチ痕跡があると買取不可、'
        '本日は郵送と大須店頭の両方で受付、持ち込みは14〜19時予定、規定数に達し次第締切、中身すり替え品は警察へ連絡するとのことです。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}
for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    '買取サムライ 公式X 2026-12-11 14:00 JST「12/11本日の買取価格です」'
    '（添付4枚＝ポケモン①MEGA/SV・ポケモン②旧弾・ワンピース・DBその他の買取価格表をorig原寸DLし、'
    '収録ポケカ18SKU・ワンピ12SKUを絵柄・セット名・シュリンク有無・価格まで1件ずつ目視照合。'
    'ポケカ＝30th 18,500/16,500・メガドリームex 11,000/9,500・アビスアイ7,000・ストームエメラルダ7,100/5,700・'
    'テラスタルフェスex 14,500/13,500・151 36,000・超電ブレイカー22,000/20,000、'
    'ワンピ＝OP-17 8,600・OP-18 6,400・EB-03 11,000・EB-05 7,500・OP-01 27,000・OP-05 33,000・OP-16 7,200／'
    'https://x.com/kaitori_samurai/status/2131252644958413028）',
]

for s in d['stores']:
    if s['id'] == 'samurai':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/11 14:00投稿の買取表4枚で収録30SKUを全件照合：OP-17 8,500→8,600（単独1位）・EB-03 10,500→11,000（1位タイ）・'
            'メガドリームex 有10,800→11,000/無9,000→9,500（2位タイ）・アビスアイ6,700→7,000・'
            'ストームエメラルダ有7,000→7,100/無5,500→5,700・メガブレイブ/メガシンフォニア有6,800→7,000/無5,400→5,800・'
            'ニンジャスピナー/ムニキスゼロ6,300→6,500・インフェルノX 12,800→13,000・テラスタルフェスex 14,000→14,500/13,000→13,500・'
            '151 35,000→36,000・超電ブレイカー無15,000→20,000・ロケット団の栄光17,500→18,000・30th無16,000→16,500・'
            'OP-18 6,800→6,400。20ボックス以上送料無料（通常弾のみ・通常弾限定）・パックのサーチ痕跡買取不可・'
            '持ち込み14〜19時予定・規定数で締切。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
