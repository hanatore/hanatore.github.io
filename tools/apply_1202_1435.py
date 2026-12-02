#!/usr/bin/env python3
"""2026-12-02 14:35枠（14時以降更新組）の買取表を data.json に反映する。

出典（すべてXの買取表画像を原寸DL→目視照合、または公式サイトの実データ）:
  買取サムライ 12/02 14:00頃 BOX買取表（ポケモン①）
    https://x.com/kaitori_samurai/status/2127991016540283303
  買取番長 12/02 14:12 ポケカ買取表（ハドウシーカー・2枚目/3枚目）・30th・OP-18
    https://x.com/KaitoriBancho/status/2127994693585912138
    https://x.com/KaitoriBancho/status/2127994876759560597
    https://x.com/KaitoriBancho/status/2127994007557140558
  GIRAFULL名古屋大須 12/02 13:55 ポケカ買取表（WANTED 3枚）
    https://x.com/GIRAFULL_nagoya/status/2127990587454607495
  買取ホムラ 公式サイト ポケカBOX表・ワンピBOX表 最終更新 2026-12-02 12:14
    https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/
    https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/
  KoDuckYa大須 12/02 14:35 減額なしBOX買取表（3枚の1枚目）
    https://x.com/KoDuckYa/status/2128001023931490620
  PDG名古屋駅前 12/02 13:40 BOX買取表（2026年12月2日更新）
    https://x.com/PDG_nagoya/status/2127977581110829291
  リプレイ名古屋大須 12/02は店休日（12/01 23:00投稿「明日12/2(水)は店休日」）
    https://x.com/replay_oosu/status/2127696623794233364
    12/01の30th¥16,000ピックアップは当日限り→オファー削除
"""
import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent.parent
P = BASE / 'data.json'
d = json.loads(P.read_text(encoding='utf-8'))
TODAY = '2026-12-02'
changes = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def card(cid):
    for c in d['cards']:
        if c['id'] == cid:
            return c
    raise KeyError(cid)


def set_offer(container, storeId, price, note, url, cond='sealed'):
    """既存オファーの価格/asOf/出典を更新（無ければ追加）。"""
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (o.get('cond') or 'sealed') == cond:
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), storeId, cond, o['price'], price))
            o['price'] = price
            o['asOf'] = TODAY
            o['source'] = 'actual'
            o['sourceUrl'] = url
            o['note'] = note
            return True
    container['offers'].append({'storeId': storeId, 'type': 'buy', 'cond': cond, 'price': price,
                               'asOf': TODAY, 'source': 'actual', 'sourceUrl': url, 'note': note})
    changes.append((container.get('name') or container.get('id'), storeId, cond, None, price))
    return True


def drop_offer(container, storeId, cond=None):
    before = len(container['offers'])
    container['offers'] = [o for o in container['offers']
                           if not (o['storeId'] == storeId and o['type'] == 'buy'
                                   and (cond is None or (o.get('cond') or 'sealed') == cond))]
    if len(container['offers']) != before:
        changes.append((container.get('name') or container.get('id'), storeId, cond, 'deleted', None))


# ---------------- 買取サムライ 12/02 ----------------
SU = 'https://x.com/kaitori_samurai/status/2127991016540283303'
SN = '買取サムライ 12/02 14:00頃のBOX買取表（ポケモン①・X画像と目視照合）'
sam = {
    'hadou': (6800, 6000), '30th': (15600, 13500), 'megabrave': (6300, 5400),
    'infernox': (13500, 10000), 'terastal': (14000, 13000), 'f151': (35000, 32000),
    'supervolt': (22000, 15000), 'paradise': (14500, None), 'blackbolt': (20000, 16000),
    'whiteflare': (19000, 15500), 'rocket': (18000, None), 'heatwave': (16800, 12000),
    'munikis': (6300, 5800), 'ninjaspinner': (6300, 5800), 'abysseye': (6100, 5400),
    'stormemerald': (6500, 5200), 'megasymphonia': (6200, 5400), 'megadream': (9700, 8500),
}
for k, (s, o) in sam.items():
    assert set_offer(box(k), 'samurai', s, SN, SU, 'sealed'), k
    if o is not None:
        assert set_offer(box(k), 'samurai', o, SN, SU, 'opened'), k
    else:
        drop_offer(box(k), 'samurai', 'opened')

# ---------------- 買取番長 12/02 ----------------
BU = 'https://x.com/KaitoriBancho/status/2127994693585912138'
BN = '買取番長 12/02 14:12のポケカ買取表（シュリ有=上段／無=下段・X画像と目視照合）'
B30 = 'https://x.com/KaitoriBancho/status/2127994876759560597'
BOP = 'https://x.com/KaitoriBancho/status/2127994007557140558'
ban = {
    'hadou': (6700, 6000), 'blackbolt': (20000, 15000), 'whiteflare': (19500, 14500),
    'heatwave': (17000, 12000), 'rocket': (19000, 14500), 'terastal': (14000, 11500),
    'megadream': (9000, 8500), 'stormemerald': (6400, 5200), 'abysseye': (6200, 5500),
    'ninjaspinner': (6200, 5800), 'munikis': (6500, 6200), 'infernox': (13300, 9000),
    'supervolt': (25600, 16000), 'paradise': (14500, 10000),
}
for k, (s, o) in ban.items():
    assert set_offer(box(k), 'bancho', s, BN, BU, 'sealed'), k
    assert set_offer(box(k), 'bancho', o, BN, BU, 'opened'), k
for k, (s, o) in {'megabrave': (6200, None), 'megasymphonia': (6000, None)}.items():
    assert set_offer(box(k), 'bancho', s, BN, BU, 'sealed'), k
    drop_offer(box(k), 'bancho', 'opened')
assert set_offer(box('30th'), 'bancho', 16000, '買取番長 12/02 14:13の30th CELEBRATION買取（シュリ有）', B30, 'sealed')
assert set_offer(box('30th'), 'bancho', 14500, '買取番長 12/02 14:13の30th CELEBRATION買取（シュリ無）', B30, 'opened')
assert set_offer(box('op18'), 'bancho', 6600, '買取番長 12/02 14:11のワンピ買取表（OP-18 未開封BOX）', BOP, 'sealed')

# ---------------- GIRAFULL 名古屋大須 12/02 ----------------
GU = 'https://x.com/GIRAFULL_nagoya/status/2127990587454607495'
GN = 'GIRAFULL名古屋大須 12/02 ポケカ買取表（WANTED・X画像と目視照合）'
gir = {
    'mega-lucario-mur': 40000, 'mega-lucario-sar': 11000, 'mega-lucario-sr': 1800,
    'mega-absol-sar': 4000, 'mega-garchomp-sar': 4000, 'mega-garchomp-sr': 600,
    'koruni-sr': 700, 'telepath-energy-sr': 800, 'm7-lucario-rr': 500,
    'koruni-sar': 2000, 'maxi-sar': 1800, 'symbola-sar': 700,
    'blastoise-ar': 700, 'ninetales-ar': 200, 'riolu-ar': 200, 'regigigas-ar': 200,
}
for k, v in gir.items():
    c = card(k)
    hit = [o for o in c['offers'] if o['storeId'] == 'girafull']
    assert hit, k
    assert set_offer(c, 'girafull', v, GN, GU, hit[0].get('cond') or 'sealed'), k

# ---------------- 買取ホムラ 12/02 12:14 ----------------
HU_P = 'https://kaitori-homura.com/column/2026/10/21/pokemon-box-buyback-price-list/'
HU_O = 'https://kaitori-homura.com/column/2026/10/21/onepiece-box-buyback-price-list/'
HN = '買取ホムラ公式 12/02 12:14更新のポケカBOX買取表'
hom = {
    'hadou': (6500, 6000), '30th': (16200, 15500), 'stormemerald': (6000, 5600),
    'abysseye': (5800, 5500), 'munikis': (7000, 6600), 'megabrave': (6200, 5600),
    'megasymphonia': (5800, 5300), 'heatwave': (16600, 16000), 'terastal': (15000, 14500),
    'supervolt': (25500, 25000), 'paradise': (15000, 14200),
}
for k, (s, o) in hom.items():
    assert set_offer(box(k), 'homura', s, HN, HU_P, 'sealed'), k
    assert set_offer(box(k), 'homura', o, HN, HU_P, 'opened'), k
for k, v in {'blackbolt': 18000, 'whiteflare': 17000, 'rocket': 17000, 'f151': 35000}.items():
    assert set_offer(box(k), 'homura', v, HN + '（シュリンク有の掲載なし）', HU_P, 'opened'), k
    drop_offer(box(k), 'homura', 'sealed')
HON = '買取ホムラ公式 12/02 12:14更新のワンピBOX買取表'
for k, v in {'op18': 5200, 'eb01': 18800, 'op01': 30000, 'eb04': 13000, 'eb02': 20000,
             'eb03': 8500, 'prb01': 18000, 'prb02': 8600, 'op05': 38000}.items():
    assert set_offer(box(k), 'homura', v, HON, HU_O, 'sealed'), k

# ---------------- KoDuckYa 大須 12/02 ----------------
KU = 'https://x.com/KoDuckYa/status/2128001023931490620'
KN = 'KoDuckYa大須 12/02 14:35の減額なしBOX買取表（店頭のみ・X画像と目視照合）'
kod = {
    '30th': 14600, 'f151': 34000, 'megabrave': 6200, 'infernox': 12500, 'terastal': 13000,
    'supervolt': 21000, 'paradise': 13500, 'blackbolt': 19000, 'whiteflare': 18000,
    'rocket': 17000, 'heatwave': 15600, 'munikis': 6000, 'ninjaspinner': 6000,
    'abysseye': 6000, 'stormemerald': 6400, 'megasymphonia': 5800, 'megadream': 9200,
}
for k, v in kod.items():
    note = KN
    if k in ('30th', 'f151'):
        note = KN + '（11/29に受付終了していたが12/02表に再掲載＝受付再開）'
    assert set_offer(box(k), 'koduckya', v, note, KU, 'sealed'), k

# ---------------- PDG 名古屋駅前 12/02 ----------------
PU = 'https://x.com/PDG_nagoya/status/2127977581110829291'
PN = 'PDG名古屋駅前 12/02 13:40のBOX買取表（2026年12月2日更新）'
assert set_offer(box('30th'), 'pdg', 14000, PN, PU, 'sealed')
for k, v in {'heatwave': 14000, 'megadream': 8000, 'ninjaspinner': 5000}.items():
    assert set_offer(box(k), 'pdg', v, PN, PU, 'sealed'), k

# ---------------- リプレイ 12/02 店休日：12/01当日限りの表は終了として明記 ----------------
# 価格は最終確認値として残し、12/01当日限りで受付終了したことをnoteに明記する（12/02は店休日）。
END = '／12/01当日限りの表で受付終了（12/02は店休日・次回12/03 12:00〜）'
for b in d['boxes']:
    for o in b['offers']:
        if o['storeId'] == 'replay' and o.get('asOf') == '2026-12-01' and '当日のみ' in (o.get('note') or '') and END not in o['note']:
            o['note'] = o['note'] + END
for c in d['psaCards']:
    for o in c['offers']:
        if o['storeId'] == 'replay' and o.get('asOf') == '2026-12-01' and END not in (o.get('note') or ''):
            o['note'] = (o.get('note') or '') + END

# ---------------- 店舗メモ・確認日 ----------------
store_notes = {
    'samurai': '大須で現金買取・郵送可。5BOX以上で対面取引可。申込は公式LINE、DM不可。12/02 14:00頃のBOX表はハドウシーカー6,800・30th15,600など。',
    'bancho': '持ち込みのみ・現金買取（振込希望は当日入金対応）。BOX買取価格をXで日次更新、規定数で価格変更。店舗前に駐車場2台。再シュリンク品は通報対象。12/02 14:12の表はハドウシーカー6,700・30th16,000（シュリ無14,500）。PSA10（AR/CHR）¥4,000保証／PSA9（AR/CHR）¥2,000保証（画像更新日2026.11.16・同一カードお一人5枚まで・状態により減額）。',
    'girafull': '2025年4月オープンのトレカ専門店。買取表はXで「WANTED」形式の画像で更新。12/02はハドウシーカーのMUR¥40,000（11/30の¥35,000からUP）・SAR¥11,000・SR¥1,800・RR¥500。旧裏・ADV・eカードの高価買取表も投稿している。',
    'koduckya': '4Fが販売フロア（ビルは4F・5F）。Xで「減額なしBOX買取表」とPSA10買取表を毎日更新。12/02 14:35の減額なしBOX表でハドウシーカー以外のBOXを更新（インフェルノX¥12,500・メガドリームex¥9,200など値下げ、151は¥34,000で受付再開）。郵送買取・郵送販売はLINE（@590jdk…）で受付、BOX表の郵送は対象外の回あり。PSA10表は12/02も更新（当アプリはPSAデータ未収録）。',
    'replay': '店頭買取。12/02(水)は店休日（次営業日12/03(木)12:00〜、郵送・DMは12/03から順次）。買取受付は当日のX告知どおり（12/01は13:30〜・当日のみ有効）。PSA10は1枚から高額買取、状態・相場・在庫で変動、ダメージ大は買取不可。12/01の30th¥16,000ピックアップは当日限りで終了したためBOXオファーから削除。',
    'pdg': '名古屋市中村区椿町14-12 セントラルWEST名駅ビル5F、13:00-20:00（買取受付19:30まで）・月曜は15:00開店。PSA10と旧裏・カードe・ヴァイスの買取が中心。12/02 13:40のBOX表は30th¥14,000・熱風¥14,000・MEGAドリームex¥8,000・ニンジャスピナー¥5,000（楽園ドラゴーナは12/02表に掲載なし）。PSA10表はポケモン・ワンピとも図版のみで、当アプリは名駅のワンピPSA10 20枚のみ収録。',
    'homura': '買取専門。公式サイトでBOX買取表を毎日更新（12/02は12:14更新・ポケカ59種）。5BOX以上送料無料・シュリンク有は減額ゼロ対象。12/02はハドウシーカー6,500・30th16,200と上昇、ストームエメラルダが買取再開（6,000/5,600）。',
    'arashi': '名駅エリア最大150席のTCG専門店。ポケカはXのテキスト買取表で高価買取を告知（11/29ハドウシーカー、11/28 MUR/SAR）。12/02はホロカ・MTG・ヴァンガード・ヴァイスの買取表のみでポケカ表の投稿なし（11/29版を維持）。',
    'toremasu': '1Fポケカ・ユニアリ、2Fデュエマ・遊戯王・DB・ワンピ。買取表はXの #トレマス買取表 で毎日更新（12/01はポケカ「超高額買取WANTED」画像2枚＝M7ハドウシーカー中心45枚）。12/02は14:40時点でポケカ買取表の投稿がなく（遊戯王の販売情報のみ）、12/01版を維持。',
    'torecamp': 'ポケカ専門。状態A〜Cの在庫価格をサイトで確認できる。買取価格はXの買取アカウント。12/02はPSA10買取表（画像2枚・12/02更新）とスタン汎用買取（リオルSVM¥700・テレパス超エネルギーM3¥500）のみで、シングル買取表は12/01版を維持。当アプリはトレカキャンプのPSA10データ未収録。',
    'otachu': '宅配買取（秋葉原5号店）。公式サイトのポケカBOX表は「2026年12月1日 買取情報」のまま（12/02更新なし、12/01の実データで収録済み）。',
}
for s in d['stores']:
    if s['id'] in store_notes:
        s['note'] = store_notes[s['id']]
    if s['id'] in ('samurai', 'bancho', 'girafull', 'koduckya', 'replay', 'pdg', 'homura', 'arashi'):
        s['lastChecked'] = TODAY

# ---------------- meta ----------------
m = d['meta']
m['updatedAt'] = '2026-12-02T14:55:00+09:00'
m['version'] = '0.8.5'
m['disclaimer'] = ('個人用プロトタイプです。掲載価格は2026-11-27〜12-02に店舗X・各店サイト・集計サイト・'
                   'お宝創庫グループPOSで確認した実データのみを収録しています（未確認店舗は空欄）。'
                   'PSA10は鑑定品の買取価格で、ケース割れ・インクド・日焼け・旧ラベルなどで減額・返却になることがあります。'
                   '売る前に必ず各店の最新買取表と店頭査定を確認してください。')

new_sources = [
    '買取サムライ X @kaitori_samurai 12/02 14:00頃 ポケモン①BOX買取表（ハドウシーカー6,800／30th15,600／15135,000ほか／https://x.com/kaitori_samurai/status/2127991016540283303）',
    '買取番長 X @KaitoriBancho 12/02 14:12 ポケカBOX買取表・14:13 30th CELEBRATION・14:11 ワンピBOX表（OP-18 6,600／https://x.com/KaitoriBancho/status/2127994693585912138）',
    'GIRAFULL名古屋大須 X @GIRAFULL_nagoya 12/02 ポケカ買取表WANTED 3枚（メガルカリオZex MUR40,000・SAR11,000／https://x.com/GIRAFULL_nagoya/status/2127990587454607495）',
    '買取ホムラ 公式サイト ポケカBOX買取表 最終更新 2026-12-02 12:14（59種・ハドウシーカー6,500／30th16,200）',
    '買取ホムラ 公式サイト ワンピースBOX買取表 最終更新 2026-12-02 12:14（OP-18 5,200／OP-01 30,000）',
    'KoDuckYa 大須店 X @KoDuckYa 12/02 14:35 減額なしBOX買取表（151 34,000・インフェルノX 12,500／https://x.com/KoDuckYa/status/2128001023931490620）',
    'PDG Collector\'s Shop 名古屋駅前店 X @PDG_nagoya 12/02 13:40 BOX買取表（2026年12月2日更新・30th14,000／https://x.com/PDG_nagoya/status/2127977581110829291）',
    'リプレイ名古屋大須店 X @replay_oosu 12/02は店休日（12/01夜の告知・次営業日12/03）',
]
m['sources'] = new_sources + [s for s in m['sources'] if s not in new_sources]

notices = [
    {
        'date': TODAY,
        'shop': '14:35枠（14時以降更新組）',
        'game': 'pokeca',
        'storeId': '',
        'title': '12/02午後：サムライはハドウシーカー6,800・30th15,600、番長は6,700/16,000、ホムラは30th16,200で最高値更新／コダック屋はインフェルノX12,500へ',
        'body': ('14時以降更新の買取サムライ・買取番長・GIRAFULL・買取ホムラ・KoDuckYa・PDGを反映しました。'
                 'ハドウシーカーはサムライ6,600→6,800（現在の名古屋最高値）、番長6,100→6,700、ホムラ6,000→6,500、'
                 'コダック屋は表に掲載がなく据え置き。30th CELEBRATIONはホムラ15,500→16,200が最高値、番長15,500→16,000、'
                 'サムライ14,800→15,600、コダック屋15,000→14,600。151はコダック屋が38,000→34,000へ下げ（受付再開）、'
                 'サムライ・ホムラは35,000据え置き。値下げはKoDuckYaが大きく、インフェルノX16,000→12,500、'
                 'ロケット団19,000→17,000、ホワイトフレア20,000→18,000、熱風16,500→15,600、メガドリームex10,000→9,200。'
                 'GIRAFULLはハドウシーカーのメガルカリオZex MURが35,000→40,000、SAR7,500→11,000と大幅UP。'
                 'リプレイは12/02が店休日のため、12/01当日限りの30th¥16,000ピックアップとPSA10表は「当日限りで受付終了」と明記しました（価格は最終確認値として残しています）。'
                 '竜星の嵐・トレマス大須・トレカキャンプ（シングル）・おたちゅうは12/02のポケカ買取表が未投稿のため据え置きです。')
    },
    {
        'date': TODAY,
        'shop': '14:35枠（ワンピース）',
        'game': 'onepiece',
        'storeId': '',
        'title': '12/02午後ワンピ：番長OP-18 6,400→6,600、ホムラはOP-18 5,200・OP-01 30,000・EB-01 18,800へ微調整',
        'body': ('買取番長は12/02のワンピ買取表でOP-18 未開封BOXを6,400→6,600に更新。'
                 '買取ホムラは12/02 12:14更新でOP-18 5,500→5,200、OP-01 30,500→30,000、EB-01 19,000→18,800（他は据え置き）。'
                 'リプレイは12/02店休日、PDGは12/02のBOX表にワンピBOXの掲載がありません。')
    },
]
titles = {n['title'] for n in notices}
m['notices'] = notices + [n for n in m['notices'] if n['title'] not in titles]

with open(P, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
print('changes:', len(changes))
for c in changes:
    print(' ', c)
