# -*- coding: utf-8 -*-
"""2026-12-08 16:19枠: 海峡通信（モバイル一番）のポケカ買取表を実ページから反映。

https://www.mobile-ichiban.com/Prod/3/04 （更新日:2026年12月08日・全2ページ30商品）
ページ1（20商品）は生HTMLで取得、ページ2（10商品）はブラウザでページャー2を押して取得。
新品＝シュリンク付き新品未開封の「新品」価格のみ反映。

  ハドウシーカー BOX m7            6,500 → 6,600
  30th CELEBRATION BOX m6a        15,000（据え置き）
  ストームエメラルダ BOX m6        （未収録→6,000で追加）
  MEGAドリームex BOX m2a           9,500（据え置き）
  ポケモンカード151 BOX sv2a       40,500（据え置き）
  ブラックボルト / 楽園ドラゴーナ   12/08表に掲載なし＋サイト内検索も「該当なし」→ offer削除

掲載のあった他のBOX（エーフィ・ブラッキー9,000・FUTURISTIC BOX 37,000・スペシャルBOX各店・
旧弾BOX各種）は当アプリのBOX台帳に枠がないため店舗noteに控えるのみ。
"""
import json

P = '/workspace/toreca-navi/data.json'
d = json.load(open(P, encoding='utf-8'))
TODAY = '2026-12-08'
NOW = '2026-12-08T16:22:00+09:00'
URL = 'https://www.mobile-ichiban.com/Prod/3/04'
NOTE = ('モバイル一番（海峡通信）公式サイト ポケモン トレーディングカード買取表'
        '（更新日:2026年12月08日・新品/シュリンク付き未開封）')
changes, removed, added = [], [], []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, storeId, price, cond='sealed'):
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), o['price'], price))
            o['price'] = price
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = URL
            o['note'] = NOTE
            return True
    return False


def add_offer(container, storeId, price, cond='sealed'):
    container['offers'].append({
        'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
        'asOf': TODAY, 'source': 'actual', 'sourceUrl': URL, 'note': NOTE,
    })
    added.append((container.get('name') or container.get('id'), cond, price))


def drop_offer(container, storeId, cond='sealed'):
    keep, hit = [], None
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            hit = o
            continue
        keep.append(o)
    if hit:
        removed.append((container.get('name') or container.get('id'), hit.get('cond'), hit['price']))
        container['offers'] = keep
    return hit is not None


# ================= 12/08 更新のポケカ買取表 =================
priced = [
    ('hadou', 6600),          # 6,500 -> 6,600
    ('30th', 15000),          # 据え置き
    ('stormemerald', 6000),   # 未収録 -> 追加
    ('megadream', 9500),      # 据え置き
    ('f151', 40500),          # 据え置き
]
for bid, price in priced:
    if not set_offer(box(bid), 'kaikyo', price):
        add_offer(box(bid), 'kaikyo', price)

# 12/08表の全2ページ30商品に掲載なし・サイト内検索も「該当する商品はありませんでした」
for bid in ['blackbolt', 'paradise']:
    if not drop_offer(box(bid), 'kaikyo'):
        print('warn: kaikyo offer not found for drop:', bid)

# ================= 店舗レコード =================
for s in d['stores']:
    if s['id'] == 'kaikyo':
        s['lastChecked'] = TODAY
        s['note'] = ('海峡通信株式会社の買取店（社用X @kensei0224）。公式サイトのポケカ買取表が毎日更新され、'
                     '2026-12-08付の価格を確認（ポケモン トレーディングカード 全30商品・2ページ）。'
                     '最新弾はハドウシーカー6,600／30th CELEBRATION 15,000／ストームエメラルダ6,000／'
                     'MEGAドリームex 9,500／151 40,500。ブラックボルト・楽園ドラゴーナは12/08表から姿を消し、'
                     'サイト内検索でも該当なし（買取表から削除）。アビスアイ・ニンジャスピナー・ムニキスゼロ・'
                     'メガブレイブ・メガシンフォニアも引き続き掲載なし。30th関連はプレミアムデッキセット '
                     'エーフィ・ブラッキー9,000・FUTURISTIC BOX 37,000も掲載。旧弾はイーブイヒーローズ110,000／'
                     '蒼空ストリーム180,000／タッグオールスターズ181,000／25th GOLDEN BOX 155,000など。'
                     'ワンピースの買取カテゴリはサイトになし。トレカは店頭買取のみ。')

# ================= お知らせ =================
notice = {
    'id': 'notice-1208-1620-kaikyo',
    'date': '12/08 16:20',
    'shop': '海峡通信（モバイル一番）名古屋大須店',
    'storeId': 'kaikyo',
    'game': 'pokeca',
    'title': '海峡通信 12/08更新：ハドウシーカー6,600に値上げ・ストームエメラルダ6,000を追加、ブラックボルトと楽園ドラゴーナは掲載終了',
    'body': ('公式サイト（更新日:2026年12月08日）のポケカ買取表を全2ページ・30商品ぶん確認して反映しました。'
             '値上げ＝ハドウシーカー 6,500→6,600円。新規＝ストームエメラルダ 6,000円（当アプリ初収録）。'
             '30th CELEBRATION 15,000・MEGAドリームex 9,500・ポケモンカード151 40,500は据え置きです。'
             'ブラックボルト（前回20,000）と楽園ドラゴーナ（前回15,000）は12/08の表から外れ、'
             'サイト内検索でも「該当する商品はありませんでした」のため買取表から削除しました。'
             '同じくアビスアイ・ニンジャスピナー・ムニキスゼロ・メガブレイブ・メガシンフォニアも引き続き掲載なし。'
             '追加された旧弾はPokemon GO 20,000／シャイニースターV 17,000／黒炎の支配者15,000／'
             'バイオレットex 8,800／VSTARユニバース25,000／VMAXクライマックス30,300など（BOX台帳に枠がないため未収録）。'
             'ハドウシーカー6,600は買取サムライ・ラントゥ・ネクストジェンと同額の3位タイ（1位シンソク6,800）。'
             'ストームエメラルダ6,000は他店より低めです。'),
}
if not any(n.get('id') == notice['id'] for n in d['notices']):
    d['notices'].insert(0, notice)
if not any(n.get('id') == notice['id'] for n in d['meta']['notices']):
    d['meta']['notices'].insert(0, notice)

d['meta']['updatedAt'] = NOW
d['meta'].setdefault('sources', []).insert(
    0,
    '海峡通信（モバイル一番）名古屋大須店 公式 ポケモン トレーディングカード買取表 2026-12-08 16:20 JST'
    '（更新日:2026年12月08日・全2ページ30商品。1ページ目はcurl実HTML、2ページ目はブラウザでページャー2を'
    '押して取得し1商品ずつ照合。ハドウシーカー6,600・30th CELEBRATION 15,000・ストームエメラルダ6,000・'
    'MEGAドリームex 9,500・151 40,500。ブラックボルト・楽園ドラゴーナは掲載なし・サイト内検索も該当なし／'
    'https://www.mobile-ichiban.com/Prod/3/04）')

json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

print('updatedAt', d['meta']['updatedAt'])
print('== PRICE changes', len(changes))
for c in changes:
    print('  ', c)
print('== ADDED', len(added))
for a in added:
    print('  ', a)
print('== REMOVED', len(removed))
for r in removed:
    print('  ', r)

names = {s['id']: s['name'] for s in d['stores']}
print('== sealed top after')
for bid in ['hadou', 'stormemerald', '30th', 'megadream', 'f151']:
    b = box(bid)
    rows = sorted([o for o in b['offers'] if o['type'] == 'buy' and (o.get('cond') or 'sealed') == 'sealed'],
                  key=lambda o: -o['price'])
    print(f"   {b['name']}: " + ' / '.join(f"{names[o['storeId']]} {o['price']:,}" for o in rows[:3]))
