import json, re, sys

P = '/workspace/toreca-navi/data.json'
W = '/workspace/work-hanatore/20261205/'
d = json.load(open(P))
TODAY = '2026-12-05'
NOW = '2026-12-05T10:50:00+09:00'
DRY = '--apply' not in sys.argv
changes = []
added = []


def box(bid):
    for b in d['boxes']:
        if b['id'] == bid:
            return b
    raise KeyError(bid)


def set_offer(container, storeId, price, asOf, note, url, cond=None):
    for o in container['offers']:
        if o['storeId'] == storeId and o['type'] == 'buy' and (cond is None or (o.get('cond') or 'sealed') == cond):
            if o['price'] != price:
                changes.append((container.get('name') or container.get('id'), storeId, o.get('cond'), o['price'], price))
            o['price'] = price
            o['asOf'] = asOf
            o['source'] = 'actual'
            if url:
                o['sourceUrl'] = url
            if note is not None:
                o['note'] = note
            return True
    return False


# ================= シンソク 12/05 郵送買取価格一覧（10:33取得） =================
SU = 'https://shinsoku-tcg.com/yuso-kaitori'
SN = 'シンソク 12/05 郵送買取価格一覧（状態S・減額なし／10:33取得）'
shin = {'hadou': 6700, '30th': 17100, 'megabrave': 6000, 'infernox': 13000,
        'f151': 38100, 'blackbolt': 20000, 'whiteflare': 19000, 'rocket': 19000, 'heatwave': 16100,
        'munikis': 6500, 'ninjaspinner': 5800, 'abysseye': 5800, 'stormemerald': 6600,
        'megasymphonia': 5800, 'megadream': 10200, 'terastal': 14600}
for k, v in shin.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SN, SU)
# 超電ブレイカー・楽園ドラゴーナは12/05の一覧に掲載なし → 12/03値を据え置き

SUO = 'https://shinsoku-tcg.com/yuso-kaitori/onepiece'
SNO = 'シンソク 12/05 郵送買取価格一覧 ワンピ（状態S・減額なし／10:33取得）'
shinop = {'op18': 6600, 'eb05': 7500, 'op17': 7300, 'op16': 7100, 'eb03': 10100,
          'heroinesprecious': 12500, 'eb04': 11400, 'prb02': 8600, 'prb01': 18100,
          'eb02': 20100, 'eb01': 18200, 'op05': 38100, 'op01': 28700}
for k, v in shinop.items():
    set_offer(box(k), 'shinsoku', v, TODAY, SNO, SUO)

# ================= ラントゥ 12/05（10:35取得・バリエーション別） =================
TU = 'https://runto666.com/product-category/card/'
TN = 'Runto公式HP 買取カート価格（2026-12-05 10:35取得・シュリンク有/無）'
rt = {'hadou': (6700, 6300), '30th': (16500, 16000), 'megabrave': (6700, 6000), 'infernox': (14000, 11000),
      'terastal': (14000, 12000), 'f151': (43000, 38000), 'supervolt': (23000, 18000),
      'paradise': (14000, 12000), 'blackbolt': (20000, 18000), 'whiteflare': (18000, 16000),
      'rocket': (18000, 14000), 'heatwave': (16000, 12000), 'munikis': (6600, 6300),
      'ninjaspinner': (6400, 6200), 'abysseye': (6500, 6200), 'stormemerald': (6800, 6200),
      'megasymphonia': (6000, 5700), 'megadream': (10000, 9000)}
for k, (s, o_) in rt.items():
    note_s = TN
    note_o = TN
    if k == 'f151':
        note_s += '（シュリ有43,000は在庫切れ・受付停止）'
    if k == 'stormemerald':
        note_o += '（シュリ無6,200は在庫復活）'
    set_offer(box(k), 'runto', s, TODAY, note_s, TU, 'sealed')
    set_offer(box(k), 'runto', o_, TODAY, note_o, TU, 'opened')
rtop = {'op18': 6500, 'eb05': 7500, 'op17': 7200, 'op16': 7000, 'eb04': 12000, 'eb03': 11000,
        'prb02': 8000, 'prb01': 18000, 'eb02': 20000, 'eb01': 15000, 'op05': 35000, 'op01': 25000}
for k, v in rtop.items():
    set_offer(box(k), 'runto', v, TODAY, TN.replace('シュリンク有/無', 'ワンピBOX'), TU)

# ================= 森森買取 12/05 =================
MU = 'https://www.morimori-kaitori.jp/category/0112001'
MN = '森森買取 本日の買取価格（2026-12-05 更新／未開封BOXカテゴリ）'
mori = {'hadou': 6300, '30th': 16600, 'megabrave': 6500, 'infernox': 12000, 'terastal': 14800,
        'f151': 37500, 'supervolt': 25000, 'blackbolt': 15000, 'whiteflare': 14000, 'rocket': 16000,
        'heatwave': 16600, 'munikis': 7000, 'ninjaspinner': 6500, 'abysseye': 5600,
        'stormemerald': 6500, 'megasymphonia': 6000, 'megadream': 7800}
for k, v in mori.items():
    note = MN
    if k == 'blackbolt':
        note += '（通常BOX。デラックスBOXは21,000）'
    if k == 'whiteflare':
        note += '（通常BOX。デラックスBOXは19,000）'
    set_offer(box(k), 'morimori', v, TODAY, note, MU)
# 楽園ドラゴーナはアプリ未登録だったが本日表に掲載 → 新規追加
par = box('paradise')
if not any(o['storeId'] == 'morimori' for o in par['offers']):
    par['offers'].append({'storeId': 'morimori', 'type': 'buy', 'cond': 'sealed', 'price': 14200,
                          'asOf': TODAY, 'source': 'actual', 'sourceUrl': MU,
                          'note': MN + '（12/05 10:33時点の掲載価格）'})
    added.append(('楽園ドラゴーナ', 'morimori', 14200))
MO = 'https://www.morimori-kaitori.jp/category/2403'
MNO = '森森買取 本日の買取価格（2026-12-05 更新／ワンピースBOX）'
morop = {'op18': 4800, 'eb03': 8500, 'eb04': 12000, 'eb02': 20000, 'eb01': 18500, 'op05': 38000,
         'op01': 30000, 'prb02': 8500}
for k, v in morop.items():
    set_offer(box(k), 'morimori', v, TODAY, MNO, MO)
# op16は12/05の一覧に掲載なし → 11/30値を据え置き

# ================= トレカバンク 12/05（全4ページ走査） =================
BU = 'https://store.torecabank.com/mail_buy_list'
set_offer(box('hadou'), 'torecabank', 7000, TODAY,
          'トレカバンク郵送買取リスト（2026-12-05 10:34取得・残り1595点）', BU)
set_offer(box('prb01'), 'torecabank', 18500, TODAY,
          'トレカバンク郵送買取リスト（2026-12-05 10:34取得・残り10点）', BU)

# ================= 晴れる屋2 シングル 12/05 09:41 =================
h = json.load(open(W + 'h2.json'))
prods = h['products']
HR = 'https://www.hareruya2.com/pages/buying-list?series_name=mega'


def num(code):
    m = re.search(r'(\d{3}/\d{3})', code or '')
    return m.group(1) if m else None


hcount = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'] == 'hareruya2' and o['type'] == 'buy']
    if not offs:
        continue
    cn = num(c.get('code'))
    cands = [p for p in prods if p.get('collection_number') == cn]
    base = re.sub(r'(ex|EX|Zex|Z ex)$', '', c['name']).replace('（クリスタルタイプ）', '')
    pick = [p for p in cands if base[:4] in p['title']]
    assert len(pick) == 1, (c['id'], cn)
    o = offs[0]
    if o['price'] != pick[0]['buy_price']:
        changes.append((c['name'], 'hareruya2', o['price'], pick[0]['buy_price']))
    o['price'] = pick[0]['buy_price']
    o['asOf'] = TODAY
    o['source'] = 'actual'
    o['sourceUrl'] = HR
    o['note'] = '晴れる屋2 公式ポケカ買取リスト（2026/12/05 09:41更新）／' + cn
    hcount += 1
print('hareruya2 cards', hcount)

# ================= プレイズ（お宝創庫POS）12/05 10:21 =================
p = json.load(open(W + 'data_253.js'))
rows = p['rows']
PU = 'https://www.otakarasouko.com/traca_kaitori/'


def norm(s):
    return re.sub(r'[\s　]', '', s).replace('ex', '').replace('EX', '')


pcnt = 0
for c in d['cards']:
    offs = [o for o in c['offers'] if o['storeId'].startswith('playze_') and o['type'] == 'buy']
    if not offs:
        continue
    note0 = offs[0].get('note', '')
    m = re.search(r'／([A-Za-z0-9]+) (\d{3}/\d{3})', note0) or re.search(r'／(\d{3}/\d{3})', note0)
    code = m.group(m.lastindex) if m else None
    name = norm(c['name'])
    cands = [r for r in rows if code and isinstance(r[10], str) and r[10] == code]
    pick = [r for r in cands if name and name in norm(r[0])]
    if len(pick) != 1:
        print('  playze skip', c['id'], code, len(pick))
        continue
    for o in offs:
        if o['price'] != pick[0][3]:
            changes.append((c['name'], o['storeId'], o['price'], pick[0][3]))
        o['price'] = pick[0][3]
        o['asOf'] = TODAY
        o['source'] = 'actual'
        o['sourceUrl'] = PU
        o['note'] = 'お宝創庫グループ本部POS価格（状態A・全店共通・2026-12-05 10:21生成）／' + code
    pcnt += 1
print('playze cards', pcnt)

print('total changes', len(changes))
for c in changes:
    print('  ', c)
print('added', added)

if not DRY:
    d['meta']['updatedAt'] = NOW
    d['meta']['disclaimer'] = d['meta']['disclaimer'].replace('2026-11-27〜12-04', '2026-11-27〜12-05')
    src = d['meta'].setdefault('sources', [])
    head = [
        'シンソク 公式 郵送買取価格一覧 ポケカ（2026-12-05 10:33取得・状態S。ハドウシーカー6,800→6,700、30th17,000→17,100、ストームエメラルダ6,500→6,600、MEGAドリームex10,000→10,200、テラスタルフェス14,800→14,600、熱風16,000→16,100／https://shinsoku-tcg.com/yuso-kaitori）',
        'シンソク 公式 郵送買取価格一覧 ワンピース（2026-12-05 10:33取得・状態S。OP-18 5,000→6,600、EB-05 6,500→7,500、OP-17 7,100→7,300、OP-16 6,800→7,100、EB-03 8,600→10,100、PRB-01 17,900→18,100／https://shinsoku-tcg.com/yuso-kaitori/onepiece）',
        'ラントゥ（Runto）公式HP 買取カート価格（2026-12-05 10:35取得・バリエーション別。ハドウシーカーはシュリ有6,700/無6,300、30thはシュリ有16,500/無16,000、ストームエメラルダはシュリ有6,800/無6,200が在庫復活、151のシュリ有43,000は引き続き在庫切れ／https://runto666.com/product-category/card/）',
        '森森買取 本日の買取価格（2026年12月05日 更新・未開封BOXカテゴリ。ハドウシーカー6,300・30th16,600・メガドリームex9,800→7,800・超電ブレイカー26,000→25,000・楽園ドラゴーナ14,200／https://www.morimori-kaitori.jp/category/0112001）',
        'トレカバンク 郵送買取商品一覧（2026-12-05 10:34取得・残り1595点／PRB-01 20,500→18,500／https://store.torecabank.com/mail_buy_list）',
        '晴れる屋2 公式ポケカ買取リスト 更新日時 2026/12/05 09:41・42枚（https://www.hareruya2.com/pages/buying-list?series_name=mega ／ products_all.json）',
        'プレイズ（お宝創庫グループ）本部POS価格（2026-12-05 10:21 生成・状態A・全店共通／data_titles.js の generated_at・価格変動なし）',
        'トレカキャンプ 買取情報 X @Torecacamp_buy 12/05 09:30〜09:40はシャイニートレジャーex・テラスタルフェスex・151のシングル買取表のみで、未開封BOX表は10:35時点で未投稿',
        'KoDuckYa 大須店 X @KoDuckYa 12/05 04:18〜04:25（12/5付）はPSA10買取表の更新のみで、BOX減額なし表は10:35時点で未投稿',
        'カードラボ名古屋大須店 X @osu_clabo 12/05 10:00はデジモン・遊戯王新作の販売情報のみで、当日の買取表は未投稿',
        'おたちゅう。秋葉原5号店 ポケカBOX買取表（2026年12月1日付・行更新12/01〜12/03。12/05時点で12/04・12/05表は未投稿／https://otachu-akiba.com/1gocard/buying_price/pokemon-card-game/）',
    ]
    d['meta']['sources'] = head + src
    notices = d.setdefault('notices', [])
    notices[0:0] = [
        {'date': '2026-12-05', 'shop': '朝の10:30組', 'game': 'pokeca', 'storeId': '',
         'title': '12/05朝：30thはシンソク17,100・ラントゥ16,500へ／ハドウシーカーはシンソク・ラントゥが6,700へ',
         'body': '12/05朝の各店更新を反映しました。30th CELEBRATIONはシンソク17,000→17,100（昨日のひよこ17,300に次ぐ）、ラントゥ16,000→16,500（シュリ無15,000→16,000）、森森16,600・ルデヤ12,800は据え置き。ハドウシーカーはシンソク6,800→6,700、ラントゥはシュリ有6,800→6,700・シュリ無6,400→6,300で、トレカバンク7,000（残り99点→1,595点）が郵送勢の最高値です。ストームエメラルダはシンソク6,500→6,600・ラントゥ6,700→6,800で、ラントゥのシュリ無6,200は在庫復活。MEGAドリームexはシンソク10,000→10,200が最高値を更新した一方、森森9,800→7,800へ大幅値下げ（EXPO9,000は12/04値）。メガブレイブはラントゥ6,500→6,700、ムニキスゼロはラントゥ7,000→6,600・シュリ無6,500→6,300、ニンジャスピナーはラントゥ6,500→6,400、テラスタルフェスはシンソク14,800→14,600・ラントゥ15,000→14,000、楽園ドラゴーナはラントゥ15,000→14,000と下げました。超電ブレイカーは森森26,000→25,000（ラントゥ23,000）、151はシンソク38,100・森森37,500・ラントゥはシュリ有43,000が在庫切れでシュリ無38,000です。'},
        {'date': '2026-12-05', 'shop': '朝の10:30組（ワンピース）', 'game': 'onepiece', 'storeId': '',
         'title': '12/05朝ワンピ：シンソクがOP-18 6,600・EB-05 7,500・EB-03 10,100へ大幅アップ',
         'body': 'シンソクのワンピ郵送買取が大きく動きました。OP-18は5,000→6,600、EB-05は6,500→7,500、OP-17は7,100→7,300、OP-16は6,800→7,100、EB-03は8,600→10,100、PRB-01は17,900→18,100へ上昇（OB-02 20,100・EB-01 18,200・OP-05 38,100・OP-01 28,700・PRB-02 8,600・EB-04 11,400は据え置き）。ラントゥはOP-17 7,000→7,200、EB-03 10,000→11,000が上がり、OP-18 6,500・EB-05 7,500・OP-16 7,000・EB-04 12,000は据え置き。森森はEB-04 13,000→12,000、EB-01 19,000→18,500、PRB-02 8,600→8,500へ下げ、OP-18 4,800・OP-01 30,000・OP-05 38,000は据え置き。トレカバンクのPRB-01は20,500→18,500（残り10点）です。ルデヤは全種据え置きでした。'},
        {'date': '2026-12-05', 'shop': '晴れる屋2・プレイズ（シングル）', 'game': 'pokeca', 'storeId': 'hareruya2',
         'title': '12/05 晴れる屋2：M7のSAR・SRが小幅安（メガルカリオZex SAR 11,000→10,000、コルニの本気3,000→2,500）',
         'body': '晴れる屋2の公式買取リスト（12/05 09:41更新）でシングル42枚を更新しました。メガルカリオZex SAR（110/078）11,000→10,000、メガアブソルZex SAR 4,500→4,300、メガガブリアスZex SAR 4,700→4,500、コルニの本気SAR 3,000→2,500、マキシの熱血SAR 2,200→1,800、シンボラーex SAR 1,000→900、メガアブソルZex SR 800→700が下がりました。一方でメガルカリオZex SR（096/078）1,700→1,800、テレパス超エネルギーSR 750→800、キュウコンAR 450→500が上がり、レジギガスARは150→50へ値下げ。メガルカリオZex MURは38,000据え置きです。プレイズ（お宝創庫POS 12/05 10:21生成）は50枚を照合し価格変動なしでした。'},
        {'date': '2026-12-05', 'shop': 'BOX表 未投稿の店', 'game': 'pokeca', 'storeId': '',
         'title': '12/05朝：コダック屋・カードラボ・トレカキャンプ・おたちゅうは当日表が未投稿のため据え置き',
         'body': 'コダック屋大須は12/05未明（04:18〜04:25）にPSA10買取表を更新したのみで、BOX減額なし表はまだ出ていません（BOXは14時台の投稿が多い）。カードラボ名古屋大須は10:00にデジモン・遊戯王新作の販売情報のみ、トレカキャンプは09:30〜09:40にシャイニートレジャーex・テラスタルフェスex・151のシングル買取表を出したのみで、未開封BOX表は未投稿。おたちゅうは12/01付（行更新12/03の30th ¥13,000）のままで、12/04・12/05の表は出ていません。いずれも表が出た時点で次の枠（13:25・14:35）に反映します。'}
    ]
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=1)
    print('written')
else:
    print('DRY RUN')
