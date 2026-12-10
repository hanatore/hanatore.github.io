# -*- coding: utf-8 -*-
"""2026-12-10 14:00枠: 買取サムライの当日買取表（X投稿 2130890351359770959）を反映。

取得（2026-12-10 14:08〜14:10 JST・原寸DL）:
  https://x.com/kaitori_samurai/status/2130890351359770959 （2026-12-10 14:00:24 JST）
  添付画像4枚＝ポケモン①（メガ/ SV）、ポケモン②（旧弾）、ワンピース、DB・その他
  画像内のセット名・絵柄・シュリンク有無・価格を1件ずつ目視照合（トリミング拡大で確認）

結果:
  ポケカ18SKU（収録分すべて表にあり）:
    30th 17,200/15,000 -> 18,500/16,000
    ストームエメラルダ 6,800 -> 7,000（無5,500据え置き）
    アビスアイ 6,400 -> 6,700（無5,600据え置き）
    メガドリームex 10,000/8,500 -> 10,800/9,000
    メガブレイブ 6,300 -> 6,800（無5,400据え置き）
    メガシンフォニア 6,300 -> 6,800（無5,400据え置き）
    ハドウシーカー 有据え置き6,600・無6,000 -> 5,800
    楽園ドラゴーナ 14,500 -> 14,300（単一価格）
    ニンジャスピナー6,300/5,800・ムニキスゼロ6,300/5,800・ブラックボルト19,000/16,000・
    ホワイトフレア18,000/15,500・ロケット団の栄光17,500/無し切・熱風のアリーナ16,000/12,000・
    テラスタルフェスex14,000/13,000・超電ブレイカー22,000/15,000・151 35,000/30,000・
    インフェルノX12,800/10,000 は据え置き
  ワンピ12SKU（収録分すべて表にあり）:
    OP-17 7,000 -> 8,500（単独1位）／OP-18 6,600 -> 6,800／EB-05 7,000 -> 7,500／
    OP-01 25,000 -> 27,000／OP-05 32,000 -> 33,000／EB-03 10,000 -> 10,500／
    OP-16 7,300 -> 7,200／EB-04・EB-01・EB-02・PRB-01・PRB-02 は据え置き
"""
import json
import pathlib
import datetime

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))

TODAY = '2026-12-10'
SLOT = '12/10 14:00'
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
NOW = now.replace(microsecond=0).isoformat()
URL = 'https://x.com/kaitori_samurai/status/2130890351359770959'
NOTE = ('買取サムライ X 12/10 14:00「12/10本日の買取価格です」買取価格表画像4枚'
        '（原寸DL→絵柄・セット名・シュリンク有無・価格を1件ずつ目視照合）')

# (box id, cond) -> price
NEW = {
    ('hadou', 'sealed'): 6600, ('hadou', 'opened'): 5800,
    ('30th', 'sealed'): 18500, ('30th', 'opened'): 16000,
    ('stormemerald', 'sealed'): 7000, ('stormemerald', 'opened'): 5500,
    ('abysseye', 'sealed'): 6700, ('abysseye', 'opened'): 5600,
    ('ninjaspinner', 'sealed'): 6300, ('ninjaspinner', 'opened'): 5800,
    ('munikis', 'sealed'): 6300, ('munikis', 'opened'): 5800,
    ('megadream', 'sealed'): 10800, ('megadream', 'opened'): 9000,
    ('megabrave', 'sealed'): 6800, ('megabrave', 'opened'): 5400,
    ('megasymphonia', 'sealed'): 6800, ('megasymphonia', 'opened'): 5400,
    ('blackbolt', 'sealed'): 19000, ('blackbolt', 'opened'): 16000,
    ('whiteflare', 'sealed'): 18000, ('whiteflare', 'opened'): 15500,
    ('rocket', 'sealed'): 17500,
    ('heatwave', 'sealed'): 16000, ('heatwave', 'opened'): 12000,
    ('terastal', 'sealed'): 14000, ('terastal', 'opened'): 13000,
    ('supervolt', 'sealed'): 22000, ('supervolt', 'opened'): 15000,
    ('paradise', 'sealed'): 14300,
    ('f151', 'sealed'): 35000, ('f151', 'opened'): 30000,
    ('infernox', 'sealed'): 12800, ('infernox', 'opened'): 10000,
    ('op18', 'sealed'): 6800,
    ('eb05', 'sealed'): 7500,
    ('op17', 'sealed'): 8500,
    ('op16', 'sealed'): 7200,
    ('eb04', 'sealed'): 13000,
    ('eb03', 'sealed'): 10500,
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

changed = []
for b in d['boxes']:
    for o in b['offers']:
        if o.get('storeId') != 'samurai' or o.get('type') != 'buy':
            continue
        key = (b['id'], o.get('cond') or 'sealed')
        newp = NEW[key]
        if o.get('price') != newp:
            changed.append((b['id'], b['name'], key[1], o.get('price'), newp))
        o['price'] = newp
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = URL
        o['note'] = NOTE

print('=== changes (%d) ===' % len(changed))
for ch in sorted(changed, key=lambda x: (x[0], x[2])):
    print(f'{ch[0]} {ch[1]} [{ch[2]}] {ch[3]} -> {ch[4]}')

N = {
    'id': 'notice-1210-1400-samurai',
    'date': SLOT,
    'shop': '買取サムライ（大須）',
    'storeId': 'samurai',
    'game': '',
    'title': ('買取サムライ 12/10 14:00表：OP-17 7,000→8,500でワンピ単独1位、'
              '30th 17,200→18,500・メガドリームex 10,000→10,800で2位タイ、'
              'メガブレイブ/メガシンフォニア6,300→6,800、ハドウ無6,000→5,800（ポケカ18SKU・ワンピ12SKU全件）'),
    'body': (
        '14:00:24の買取サムライ投稿「12/10本日の買取価格です」に付いていた買取価格表4枚（ポケモン①・ポケモン②・ワンピース・DBその他）を原寸で取り込み、'
        'ハナトレに収録しているポケカ18SKU・ワンピ12SKUがすべて表にあることを確かめて、セット名・絵柄・シュリンク有無・価格を1件ずつ目視照合しました。値上がり14件・値下がり3件です。'
        'ワンピはOP-17 世界最強の戦士が7,000→8,500円で単独1位（2位買取ひよこ8,400・以下EXPO大須7,700・シンソク7,500）、'
        'OP-01 ロマンスドーン25,000→27,000円、OP-05 新時代の主役32,000→33,000円、EB-05 Heroines Edition vol.2 7,000→7,500円、'
        'OP-18 神の支配6,600→6,800円、EB-03 Heroines Edition 10,000→10,500円、OP-16 決戦の刻は7,300→7,200円です。'
        'ポケカは30th CELEBRATIONがシュリンク有17,200→18,500・無15,000→16,000円（有はブルロケと同額の2位タイ、1位買取ひよこ19,000）、'
        'メガドリームexが有10,000→10,800・無8,500→9,000円（有はシンソク・ブルロケと同額の2位タイ、1位買取ひよこ11,000）、'
        'メガブレイブ・メガシンフォニアが6,300→6,800円、アビスアイ6,400→6,700円、ストームエメラルダ6,800→7,000円、'
        'ハドウシーカーはシュリンク有6,600円据え置きで無6,000→5,800円、楽園ドラゴーナは14,500→14,300円へ下げました。'
        'ニンジャスピナー6,300/5,800・ムニキスゼロ6,300/5,800・ブラックボルト19,000/16,000・ホワイトフレア18,000/15,500・'
        'ロケット団の栄光17,500（シュリンク無しは買取終了）・熱風のアリーナ16,000/12,000・テラスタルフェスex 14,000/13,000・'
        '超電ブレイカー22,000/15,000・151 35,000/30,000・インフェルノX 12,800/10,000・EB-04 13,000・EB-01/PRB-01 17,000・'
        'EB-02 19,000・PRB-02 9,000は据え置きです。'
        '店の告知は10BOX以上で送料無料（対象は通常弾のみ）、持ち込みは14〜19時、規定数に達し次第締切、パックはサーチ痕跡があると買取不可。'
        'あわせて確認した買取ひよこの「30th スペシャルデッキセットMEGA 4,400円」「御三家セット」などはハナトレ未収録のデッキ・セット類のため追加していません。'
        '順位はハナトレに本日取得済みの他店価格との比較です。'
    ),
}
for arr in (d['meta']['notices'], d['notices']):
    if not any(n.get('id') == N['id'] for n in arr):
        arr.insert(0, N)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', [])[:0] = [
    '買取サムライ 公式X 2026-12-10 14:00 JST「12/10本日の買取価格です」'
    '（添付4枚＝ポケモン①MEGA/SV・ポケモン②旧弾・ワンピース・DBその他の買取価格表を原寸DLし、'
    '収録ポケカ18SKU・ワンピ12SKUを絵柄・セット名・シュリンク有無・価格まで1件ずつ目視照合。'
    'ポケカ＝30th 18,500/16,000・メガドリームex 10,800/9,000・メガブレイブ/メガシンフォニア6,800・アビスアイ6,700・'
    'ストームエメラルダ7,000・ハドウ無5,800・楽園ドラゴーナ14,300、ワンピ＝OP-17 8,500・OP-18 6,800・EB-05 7,500・'
    'OP-01 27,000・OP-05 33,000・EB-03 10,500・OP-16 7,200／https://x.com/kaitori_samurai/status/2130890351359770959）',
]

for s in d['stores']:
    if s['id'] == 'samurai':
        s['lastChecked'] = TODAY
        s['note'] = s['note'].rstrip() + (
            ' 12/10 14:00投稿の買取表4枚で収録30SKUを全件照合：OP-17 7,000→8,500（ワンピ単独1位）・'
            '30th 有17,200→18,500/無15,000→16,000（2位タイ）・メガドリームex 有10,000→10,800/無8,500→9,000（2位タイ）・'
            'メガブレイブ/メガシンフォニア6,300→6,800・アビスアイ6,400→6,700・ストームエメラルダ6,800→7,000・'
            'ハドウ無6,000→5,800・楽園ドラゴーナ14,500→14,300・OP-18 6,600→6,800・EB-05 7,000→7,500・'
            'OP-01 25,000→27,000・OP-05 32,000→33,000・EB-03 10,000→10,500・OP-16 7,300→7,200。'
            '10BOX以上送料無料（通常弾のみ）・持ち込み14〜19時・規定数で締切。')

P.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('updatedAt', d['meta']['updatedAt'])
